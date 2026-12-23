"""Qualify a local Docker runc worker with synthetic inputs and fixed Python."""
import argparse
from contextlib import nullcontext
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory, mkdtemp

from geoagent_harness.agents.roles.planner.python_proposal import CodeReply, _assemble_csv_script
from geoagent_harness.contracts.code_step import CodeStep
from geoagent_harness.contracts.planning import PlannerResult, PlanStep, WorkflowPlan
from geoagent_harness.contracts.task_context import RunContext
from geoagent_harness.core.policy.approvals.service import plan_sha256
from geoagent_harness.core.policy.code_step import CODE_STEP_SKILL, issue_code_step_approval
from geoagent_harness.core.policy.write_policy import session
from geoagent_harness.task_actions import code_dispatch
from geoagent_harness.task_actions.code_resume import assess_code_resume
from geoagent_harness.task_actions.code_artifact_access import code_run_evidence
from geoagent_harness.workspaces.code_artifacts import grant_artifact_read, open_code_artifact
from geoagent_harness.workspaces.code_outputs import CodeOutputError
from geoagent_harness.workspaces.run_workspace import RunWorkspaceStore
from geoagent_harness.workspaces.sandbox.docker_runtime import SandboxError, docker

ISOLATION_CHECK = """
import errno
import os
from pathlib import Path
import socket

assert os.getuid() == 65534
assert [name for _, name in socket.if_nameindex()] == ['lo']
assert sorted(os.listdir('/inputs')) == ['0']
assert int(Path('/sys/fs/cgroup/pids.max').read_text()) == 32
assert int(Path('/sys/fs/cgroup/memory.max').read_text()) == 64 * 1024**2
source = Path('/inputs/0')
assert source.read_text() == 'count\\n1\\n'
try:
    source.write_text('changed')
except OSError as error:
    assert error.errno == errno.EROFS
else:
    raise AssertionError('Input mount is writable')
try:
    Path('/unexpected').write_text('changed')
except OSError as error:
    assert error.errno in {errno.EROFS, errno.EACCES}
else:
    raise AssertionError('Root filesystem is writable')
Path('result.csv').write_text('count\\n1\\n')
try:
    Path('over-budget').write_bytes(b'x' * (2 * 1024**2))
except OSError as error:
    assert error.errno == errno.ENOSPC
else:
    raise AssertionError('Scratch limit was not enforced')
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--keep-fixture', action='store_true',
                        help='Retain the generated temporary project for Studio validation.')
    options = parser.parse_args()
    image_id = docker('image', 'inspect', '--format', '{{.Id}}',
                      'actioncharter-code-worker:qualification').decode().strip()
    prefix = 'actioncharter-code-qualification-'
    fixture = (nullcontext(mkdtemp(prefix=prefix)) if options.keep_fixture
               else TemporaryDirectory(prefix=prefix))
    with fixture as directory:
        root = Path(directory)
        source = root / 'data/input/source.csv'
        source.parent.mkdir(parents=True)
        source.write_bytes(b'count\n1\n')
        store = RunWorkspaceStore(root)
        wrapped = _assemble_csv_script(CodeReply.model_validate({
            'source_lines': ['def transform(rows):', "    yield (sum(int(row['count']) for row in rows),)"],
            'output': {'min_rows': 1, 'max_rows': 1, 'max_bytes': 1024,
                       'columns': [{'name': 'count', 'type': 'integer', 'nullable': False}]},
        }))
        cases = {}
        for case, code, expected, seconds in (
            ('runtime_isolation', ISOLATION_CHECK, None, 10),
            ('wrapped_calculation', wrapped.code, None, 10),
            ('invalid_column_type', "open('result.csv', 'w').write('count\\nnot-an-integer\\n')", 'declared type', 10),
            ('oversized_output', "open('result.csv', 'w').write('x' * 1025)", 'Code worker failed', 10),
            ('worker_error', 'raise RuntimeError()', 'Code worker failed', 10),
            ('deadline_cleanup', 'import time\ntime.sleep(20)', 'time budget', 2),
        ):
            proposal = CodeStep.model_validate({
                'kind': 'code', 'language': 'python', 'image': image_id,
                'code': code, 'code_sha256': sha256(code.encode()).hexdigest(),
                'inputs': [{'path': 'source.csv', 'sha256': sha256(source.read_bytes()).hexdigest()}],
                'outputs': [{'name': 'result.csv', 'contract': 'tabular', 'min_rows': 1, 'max_rows': 1,
                             'max_bytes': 1024, 'columns': [
                                 {'name': 'count', 'type': 'integer', 'nullable': False}]}],
                'limits': {'cpu_seconds': 10, 'memory_mb': 64, 'scratch_mb': 1, 'wall_seconds': seconds},
            })
            run = store.create(['source.csv'])
            plan = WorkflowPlan(summary='Docker acceptance fixture', steps=[PlanStep(
                step_id='step_1', skill=CODE_STEP_SKILL, purpose='Docker fixture',
                arguments={'proposal': proposal.model_dump(mode='json')},
                requires_approval=True, validation_required=True,
            )])
            if options.keep_fixture and code == wrapped.code:
                plans = root / 'plans'
                plans.mkdir(mode=0o700)
                (plans / 'studio-code-fixture.json').write_text(PlannerResult(
                    model='synthetic-fixture', original_request='Verify the staged fixture and export its count.',
                    context_references=[], plan=plan,
                ).model_dump_json(), encoding='utf-8')
                increment = _assemble_csv_script(CodeReply.model_validate({
                    'source_lines': ['def transform(rows):',
                                     "    yield (sum(int(row['count']) for row in rows) + 1,)"],
                    'output': wrapped.output.model_dump(exclude={'name', 'contract'}),
                }))
                consumer = CodeStep.model_validate(proposal.model_dump(mode='json') | {
                    'code': increment.code, 'code_sha256': sha256(increment.code.encode()).hexdigest(),
                    'inputs': [], 'artifact_inputs': [{'source_step': 'step_1', 'name': 'result.csv'}],
                })
                multi = WorkflowPlan(summary='Studio verified artifact fixture', steps=[
                    plan.steps[0],
                    PlanStep(step_id='step_2', skill=CODE_STEP_SKILL, purpose='Add one to the verified count',
                             depends_on=['step_1'], arguments={'proposal': consumer.model_dump(mode='json')},
                             requires_approval=True, validation_required=True),
                ])
                multi_filename = f'planner-plan.{plan_sha256(multi)}.json'
                (plans / multi_filename).write_text(PlannerResult(
                    model='synthetic-fixture', original_request='Produce a CSV and increment its verified count.',
                    context_references=[], plan=multi,
                ).model_dump_json(), encoding='utf-8')
            scope = dict(project_root=root, allowed_image=proposal.image)
            with session(root, enabled=True):
                approval, _ = issue_code_step_approval(
                    plan, 'step_1', **scope, available_inputs={i.path: i.sha256 for i in proposal.inputs},
                    confirmed_plan_sha256=plan_sha256(plan), confirmed_review_sha256=proposal.review_sha256(),
                    approver='Docker fixture', reason='Synthetic acceptance',
                )
                args = dict(**scope, run_id=run.run_id, approval_id=approval.approval_id)
                code_dispatch.bind_code_run(plan, 'step_1', **args)
                try:
                    receipt = code_dispatch.execute_approved_code_step(plan, 'step_1', **args)
                except (CodeOutputError, SandboxError) as error:
                    if expected is None or expected not in str(error):
                        raise
                    workspace = store.directory / run.run_id
                    assert list((workspace / 'outcomes').iterdir()) == []
                    rejected = json.loads((workspace / 'code-rejections/step_1.json').read_text())
                    assert rejected['cleanup_confirmed']
                    assert rejected['outcome'] == ('invalid_output' if isinstance(error, CodeOutputError)
                                                   else 'worker_failed')
                else:
                    assert expected is None and receipt.image_id == image_id and receipt.outputs[0].row_count == 1
                    with open_code_artifact(store, run.run_id, 'step_1', 'result.csv',
                                            reader_run_id=run.run_id) as file:
                        assert file.read() == b'count\n1\n'
                    result = subprocess.run([
                        sys.executable, '-m', 'geoagent_harness.apps.cli.main', 'read-code-artifact',
                        run.run_id, 'step_1', 'result.csv', '--project-root', str(root),
                    ], check=True, capture_output=True, timeout=30)
                    assert result.stdout == b'count\n1\n'
            if case == 'wrapped_calculation':
                reopened = assess_code_resume(plan, 'step_1', **args)
                assert reopened['disposition'] == 'completed_approval_expired'
                assert reopened['verified_csv_rows'] == {'result.csv': 1}
                reader = store.create(['source.csv'])
                artifact = (store, run.run_id, 'step_1', 'result.csv')
                try:
                    with open_code_artifact(*artifact, reader_run_id=reader.run_id):
                        raise AssertionError('An unrelated run read a verified artifact')
                except CodeOutputError as error:
                    assert str(error) == 'No artifact grant for this run'
                grant_artifact_read(*artifact, reader.run_id)
                with open_code_artifact(*artifact, reader_run_id=reader.run_id) as file:
                    assert file.read() == b'count\n1\n'
                cases['cross_run_artifact_without_grant'] = 'refused'
                cases['named_grant'] = 'verified_read'
                cases['reopen_after_write_session'] = reopened['disposition']
            observation = code_run_evidence(RunContext(str(root), run_id=run.run_id))['stages'][0]
            expected_status = ('published' if expected is None else
                               'invalid_output' if expected == 'declared type' else 'worker_failed')
            assert observation['status'] == expected_status
            assert [event['stage'] for event in observation['events']][:2] == ['prepared', 'starting_worker']
            assert not docker('ps', '-a', '--filter', 'label=org.actioncharter.job=code-qualification').splitlines()[1:]
            cases[case] = observation['status']
        assert source.read_bytes() == b'count\n1\n'
    evidence = {
        'image_id': image_id, 'cases': cases, 'approved_fixture_publication': 'passed',
        'image_admission': 'verified_local_id', 'cli_csv_read': 'passed',
        'failed_and_timed_out_jobs_removed': True, 'stage_evidence': 'passed', 'wrapped_calculation': 'passed',
    }
    if options.keep_fixture:
        evidence['fixture_project'] = directory
        evidence['studio_plan_filename'] = 'studio-code-fixture.json'
        evidence['studio_workflow_filename'] = multi_filename
    print(json.dumps(evidence))


if __name__ == '__main__':
    main()
