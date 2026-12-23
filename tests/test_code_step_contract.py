from datetime import datetime, timedelta, timezone
from hashlib import sha256

import pytest
from pydantic import ValidationError

from geoagent_harness.contracts.code_step import CodeStep
from geoagent_harness.contracts.planning import PlanStep, WorkflowPlan
from geoagent_harness.core.policy.approvals.schemas import ApprovalRecord
from geoagent_harness.core.policy.approvals.service import plan_sha256
from geoagent_harness.core.policy.code_step import (
    CODE_STEP_SKILL, CodeStepPolicyError, check_code_review_binding, verify_code_step_approval,
)
from geoagent_harness.core.policy.write_policy import bind, session, ticket
from geoagent_harness.platform.storage.metadata import transaction
from geoagent_harness.platform.storage.protected_sources import COLLECTION, path_key


@pytest.fixture
def proposal():
    code = '# Review fixture\n'
    return dict(kind='code', language='python', image='actioncharter-code-worker@sha256:' + 'a' * 64,
                code=code, code_sha256=sha256(code.encode()).hexdigest(),
                inputs=[{'path': 'source.csv', 'sha256': 'b' * 64}],
                outputs=[{'name': 'result.csv', 'contract': 'tabular', 'min_rows': 1, 'max_rows': 5,
                          'max_bytes': 1024, 'columns': [{'name': 'count', 'type': 'integer', 'nullable': False}]}],
                limits={'cpu_seconds': 10, 'memory_mb': 64, 'scratch_mb': 8, 'wall_seconds': 30})


@pytest.mark.parametrize('field', ['code', 'image', 'inputs', 'outputs', 'limits'])
def test_review_digest_binds_every_authorized_field(proposal, field):
    original = CodeStep.model_validate(proposal)
    if field == 'code':
        proposal['code'] += '# changed\n'
        proposal['code_sha256'] = sha256(proposal['code'].encode()).hexdigest()
    elif field == 'image':
        proposal['image'] = 'actioncharter-code-worker@sha256:' + 'c' * 64
    elif field == 'inputs':
        proposal['inputs'][0]['sha256'] = 'c' * 64
    elif field == 'outputs':
        proposal['outputs'][0]['max_rows'] += 1
    else:
        proposal['limits']['wall_seconds'] += 1
    with pytest.raises(CodeStepPolicyError, match='review digest'):
        check_code_review_binding(CodeStep.model_validate(proposal),
                                  recorded_review_sha256=original.review_sha256())


def test_contract_rejects_unsafe_paths_and_unpinned_images(proposal):
    proposal['outputs'][0]['name'] = '../result.csv'
    proposal['image'] = 'actioncharter-code-worker:latest'
    with pytest.raises(ValidationError) as invalid:
        CodeStep.model_validate(proposal)
    assert {error['loc'][0] for error in invalid.value.errors()} == {'image', 'outputs'}


def test_only_current_exact_ledger_approval_covers_step(proposal, tmp_path):
    step = CodeStep.model_validate(proposal)
    plan = WorkflowPlan(summary='Fixture review', steps=[PlanStep(
        step_id='step_1', skill=CODE_STEP_SKILL, purpose='Fixture',
        arguments={'proposal': step.model_dump(mode='json')},
        requires_approval=True, validation_required=True,
    )])
    now = datetime(2026, 12, 5, tzinfo=timezone.utc)
    record = ApprovalRecord(approval_id='approval-20261205t000000z-aabbccdd',
                            plan_sha256=plan_sha256(plan), step_ids=['step_1'],
                            decision='approved', approver='fixture', reason='fixture',
                            created_at=now, expires_at=now + timedelta(minutes=30))
    ledger = tmp_path / 'approvals'
    ledger.mkdir()
    (ledger / f'{record.approval_id}.json').write_text(record.model_dump_json())

    def verify(reviewed=plan, at=now):
        return verify_code_step_approval(
            reviewed, 'step_1', project_root=tmp_path, approval_id=record.approval_id,
            allowed_image=step.image, available_inputs={step.inputs[0].path: step.inputs[0].sha256}, now=at,
        )

    with pytest.raises(CodeStepPolicyError, match='session-bound'):
        verify()
    with session(tmp_path, enabled=True):
        bind(tmp_path, record, ticket(tmp_path))
        assert verify() == step
        with pytest.raises(CodeStepPolicyError, match='exact plan'):
            verify(plan.model_copy(update={'summary': 'Changed'}))
        with pytest.raises(CodeStepPolicyError, match='expired'):
            verify(at=record.expires_at)
        with transaction(tmp_path, write=True) as unit:
            item = step.inputs[0]
            unit.records(COLLECTION).put(path_key(item.path), item.sha256)
        with pytest.raises(CodeStepPolicyError, match='Protected CSV'):
            verify()


def test_issuance_records_exact_review_via_managed_session(proposal, tmp_path):
    from geoagent_harness.core.policy.code_step import issue_code_step_approval

    code = CodeStep.model_validate(proposal)
    selected = PlanStep(step_id='step_1', skill=CODE_STEP_SKILL, purpose='Review fixture',
                        arguments={'proposal': code.model_dump(mode='json')},
                        requires_approval=True, validation_required=True)
    plan = WorkflowPlan(summary='Human review fixture', steps=[selected])
    scope = dict(project_root=tmp_path, allowed_image=code.image,
                 available_inputs={item.path: item.sha256 for item in code.inputs})
    reviewed = dict(confirmed_plan_sha256=plan_sha256(plan),
                    confirmed_review_sha256=code.review_sha256(), approver='fixture operator',
                    reason='Confirm exact scope')

    with pytest.raises(CodeStepPolicyError, match='current write-policy session'):
        issue_code_step_approval(plan, 'step_1', **scope, **reviewed)
    assert not (tmp_path / 'approvals').exists()
    with session(tmp_path, enabled=True):
        for field in ('confirmed_plan_sha256', 'confirmed_review_sha256'):
            with pytest.raises(CodeStepPolicyError, match='digest'):
                issue_code_step_approval(plan, 'step_1', **scope, **(reviewed | {field: '0' * 64}))
        assert not (tmp_path / 'approvals').exists()
        record, file = issue_code_step_approval(plan, 'step_1', **scope, **reviewed)
        assert file.is_file() and record.expires_at - record.created_at == timedelta(minutes=30)
        assert verify_code_step_approval(plan, 'step_1', **scope, approval_id=record.approval_id) == code
        modified = plan.model_copy(update={'summary': 'Changed after review'})
        with pytest.raises(CodeStepPolicyError, match='exact plan'):
            verify_code_step_approval(modified, 'step_1', **scope, approval_id=record.approval_id)
    with pytest.raises(CodeStepPolicyError, match='session'):
        verify_code_step_approval(plan, 'step_1', **scope, approval_id=record.approval_id)


def test_operator_cli_reviews_then_authorizes_exact_saved_proposal(proposal, tmp_path):
    import json

    from typer.testing import CliRunner
    from geoagent_harness.apps.cli.main import app
    from geoagent_harness.contracts.planning import PlannerResult

    source = tmp_path / 'data/input/source.csv'
    source.parent.mkdir(parents=True)
    source.write_bytes(b'group,value\nA,1\n')
    proposal['inputs'][0]['sha256'] = sha256(source.read_bytes()).hexdigest()
    step = CodeStep.model_validate(proposal)
    plan = WorkflowPlan(summary='Operator review fixture', steps=[PlanStep(
        step_id='step_1', skill=CODE_STEP_SKILL, purpose='Fixture',
        arguments={'proposal': step.model_dump(mode='json')},
        requires_approval=True, validation_required=True,
    )])
    plan_root = tmp_path / 'plans'
    plan_root.mkdir()
    (plan_root / 'review.json').write_text(PlannerResult(
        model='fixture', original_request='Review fixture', context_references=[], plan=plan,
    ).model_dump_json())

    runner = CliRunner()
    command = ['review-code-step', 'review.json', 'step_1', '--project-root', str(tmp_path),
               '--worker-image', step.image]
    review = runner.invoke(app, command)
    assert review.exit_code == 0, review.output
    preview = json.loads(review.output)
    assert preview['proposal']['code'] == step.code
    assert not preview['approval_performed'] and not preview['execution_performed']
    assert not (tmp_path / 'approvals').exists()
    confirm = ['--confirm-plan', preview['plan_sha256'], '--confirm-review', preview['review_sha256'],
               '--approver', 'fixture operator', '--reason', 'Confirmed exact review']
    no_session = runner.invoke(app, command + confirm)
    assert no_session.exit_code == 2 and 'current write-policy session' in no_session.output
    with session(tmp_path, enabled=True):
        accepted = runner.invoke(app, command + confirm)
        assert accepted.exit_code == 0, accepted.output
        decision = json.loads(accepted.output)
        assert decision['approval_performed'] and not decision['execution_performed']
        assert (tmp_path / 'approvals' / f"{decision['approval_id']}.json").is_file()
        source.write_bytes(b'group,value\nA,2\n')
        stale = runner.invoke(app, command + confirm)
        assert stale.exit_code == 2 and 'matching single-file input hash' in stale.output
        assert len(list((tmp_path / 'approvals').glob('*.json'))) == 1


def test_dispatch_preflight_requires_one_current_approval_and_verified_inputs(proposal, tmp_path, monkeypatch):
    import json

    from geoagent_harness.core.policy.code_step import issue_code_step_approval
    from geoagent_harness.task_actions.code_dispatch import bind_code_run, prepare_code_dispatch
    from geoagent_harness.workspaces.run_workspace import RunWorkspaceError, RunWorkspaceStore
    from geoagent_harness.workspaces.sandbox import docker_runtime

    source = tmp_path / 'data/input/source.csv'
    source.parent.mkdir(parents=True)
    source.write_text('value\n1\n')
    digest = sha256(source.read_bytes()).hexdigest()
    proposal['inputs'][0]['sha256'] = digest
    step = CodeStep.model_validate(proposal)
    plan = WorkflowPlan(summary='Preflight fixture', steps=[PlanStep(
        step_id='step_1', skill=CODE_STEP_SKILL, purpose='Preflight fixture',
        arguments={'proposal': step.model_dump(mode='json')},
        requires_approval=True, validation_required=True,
    )])
    store = RunWorkspaceStore(tmp_path)
    run = store.create([step.inputs[0].path])
    other = store.create([step.inputs[0].path])
    image_id = 'sha256:' + 'e' * 64
    digests = []
    calls = []

    def inspect(*args):
        calls.append(args)
        return json.dumps([{'Id': image_id, 'RepoDigests': digests, 'Config': {'Labels': {
            'org.actioncharter.worker.protocol': 'sandbox-python-v1'}}}]).encode()

    monkeypatch.setattr(docker_runtime, 'docker', inspect)
    scope = dict(project_root=tmp_path, allowed_image=step.image)
    with session(tmp_path, enabled=True):
        approval, _ = issue_code_step_approval(
            plan, 'step_1', **scope, available_inputs={step.inputs[0].path: digest},
            confirmed_plan_sha256=plan_sha256(plan), confirmed_review_sha256=step.review_sha256(),
            approver='fixture', reason='Fixture review',
        )
        args = dict(**scope, approval_id=approval.approval_id)
        with pytest.raises(CodeStepPolicyError, match='stored code-run binding'):
            prepare_code_dispatch(plan, 'step_1', **args, run_id=run.run_id)
        binding = bind_code_run(plan, 'step_1', **args, run_id=run.run_id)
        assert bind_code_run(plan, 'step_1', **args, run_id=run.run_id) == binding
        with pytest.raises(CodeStepPolicyError, match='different run evidence'):
            bind_code_run(plan, 'step_1', **args, run_id=other.run_id)
        with pytest.raises(CodeStepPolicyError, match='different run evidence'):
            prepare_code_dispatch(plan, 'step_1', **args, run_id=other.run_id)
        assert not calls
        with pytest.raises(docker_runtime.SandboxError, match='admitted digest'):
            prepare_code_dispatch(plan, 'step_1', **args, run_id=run.run_id)
        scratch = store.directory / run.run_id / 'process' / 'step_1'
        assert not scratch.exists()
        digests.append(step.image)
        staged = store.directory / run.run_id / 'inputs' / run.events[1].snapshot.filename
        staged.chmod(0o644)
        staged.write_text('value\n2\n')
        staged.chmod(0o444)
        with pytest.raises(RunWorkspaceError, match='bytes changed'):
            prepare_code_dispatch(plan, 'step_1', **args, run_id=run.run_id)
        assert not scratch.exists()
        staged.chmod(0o644)
        staged.write_bytes(source.read_bytes())
        staged.chmod(0o444)
        prepared = prepare_code_dispatch(plan, 'step_1', **args, run_id=run.run_id)
        assert prepared.binding == binding and prepared.image_id == image_id
        assert prepared.workspace.scratch == scratch
        assert [item.path for item in prepared.workspace.inputs] == [staged]
        with pytest.raises(RunWorkspaceError, match='scratch already exists'):
            prepare_code_dispatch(plan, 'step_1', **args, run_id=run.run_id)
    with pytest.raises(CodeStepPolicyError, match='session'):
        prepare_code_dispatch(plan, 'step_1', **args, run_id=run.run_id)
    assert calls == [('image', 'inspect', step.image)] * 4


def test_code_output_verification(proposal):
    from io import BytesIO

    from geoagent_harness.workspaces.code_outputs import CodeOutputError, verify_code_output_stream

    def frame(data):
        return len(data).to_bytes(8, 'big') + data

    step = CodeStep.model_validate(proposal)
    data = b'count\n17\n'
    result, = verify_code_output_stream(BytesIO(frame(data)), step)
    assert (result.name, result.row_count, result.size_bytes, result.sha256) == (
        'result.csv', 1, len(data), sha256(data).hexdigest(),
    )
    for payload, error in (
        (frame(b'wrong\n17\n'), 'header'),
        (frame(b'count\nNaN\n'), 'declared type'),
        (frame(b'count\n""\n'), 'declared type'),
        (frame(b'count\n1,2\n'), 'number of fields'),
        (frame(b'count\n'), 'row minimum'),
        (frame(b'count\n' + b'1\n' * 6), 'row limit'),
        (frame(b'count\n\xff\n'), 'malformed'),
        (frame(data)[:-1], 'truncated'),
        (frame(data) + b'x', 'Unexpected bytes'),
        ((1025).to_bytes(8, 'big'), 'byte limit'),
    ):
        with pytest.raises(CodeOutputError, match=error):
            verify_code_output_stream(BytesIO(payload), step)


def test_promotion_is_all_or_nothing_and_reads_are_scoped(proposal, tmp_path):
    from io import BytesIO

    from geoagent_harness.contracts.code_step import CodeRunBinding
    from geoagent_harness.contracts.task_context import RunContext
    from geoagent_harness.task_actions.code_artifact_access import read_verified_artifact, share_verified_artifact
    from geoagent_harness.workspaces.code_artifacts import promote_code_outputs
    from geoagent_harness.workspaces.code_outputs import CodeOutputError
    from geoagent_harness.workspaces.run_workspace import RunWorkspaceStore

    proposal['outputs'].append(proposal['outputs'][0] | {'name': 'second.csv'})
    source = tmp_path / 'data/input/source.csv'
    source.parent.mkdir(parents=True)
    source.write_bytes(b'count\n17\n')
    proposal['inputs'][0]['sha256'] = sha256(source.read_bytes()).hexdigest()
    step = CodeStep.model_validate(proposal)
    store = RunWorkspaceStore(tmp_path)
    owner = store.create(['source.csv'])
    reader = store.create([])
    unrelated = store.create([])
    binding = CodeRunBinding(
        approval_id='approval-20261205t000000z-aabbccdd', run_id=owner.run_id, step_id='step_1',
        plan_sha256='1' * 64, review_sha256=step.review_sha256(), manifest_sha256=owner.events[-1].sha256,
    )
    outcomes = store.directory / owner.run_id / 'outcomes'
    valid = b'count\n17\n'

    def frame(data):
        return len(data).to_bytes(8, 'big') + data

    def promote(payload, check=lambda: None):
        return promote_code_outputs(store, binding, step, 'sha256:' + '2' * 64, BytesIO(payload), check=check)

    def interrupted():
        raise RuntimeError('Publication interrupted')

    with pytest.raises(CodeOutputError, match='declared type'):
        promote(frame(valid) + frame(b'count\ninvalid\n'))
    assert list(outcomes.iterdir()) == []
    with pytest.raises(RuntimeError, match='interrupted'):
        promote(frame(valid) * 2, check=interrupted)
    assert list(outcomes.iterdir()) == []
    record = promote(frame(valid) * 2)
    assert record.binding == binding
    assert record.code_sha256 == step.code_sha256
    assert [item.contract.name for item in record.outputs] == ['result.csv', 'second.csv']
    with pytest.raises(CodeOutputError, match='already'):
        promote(frame(valid) * 2)

    def read(run_id):
        return read_verified_artifact(RunContext(str(tmp_path), run_id=run_id), owner.run_id,
                                      binding.step_id, 'result.csv')

    with read(owner.run_id) as file:
        assert file.read() == valid

    from typer.testing import CliRunner
    from geoagent_harness.apps.cli.main import app

    command = ['read-code-artifact', owner.run_id, binding.step_id, 'result.csv',
               '--project-root', str(tmp_path)]
    cli = CliRunner()
    result = cli.invoke(app, command)
    assert result.exit_code == 0 and result.stdout_bytes == valid

    from types import SimpleNamespace
    from geoagent_harness.apps.http.dispatch import GET_ROUTES
    import re

    path = f'/api/v1/run-workspaces/{owner.run_id}/artifacts'
    route = next((pattern, action) for kind, pattern, action in GET_ROUTES
                 if kind == 'regex' and re.fullmatch(pattern, path))
    response = []
    headers = {}
    wire = BytesIO()
    handler = SimpleNamespace(
        path=path, headers={}, wfile=wire, _send=lambda *args: response.append(args),
        send_response=response.append, send_header=headers.__setitem__, end_headers=lambda: None,
    )
    http_context = SimpleNamespace(project_root=tmp_path)
    route[1](handler, http_context, re.fullmatch(route[0], path))
    status, body = response.pop()
    assert status == 200
    metadata = body['artifacts'][0]
    assert metadata['sha256'] == sha256(valid).hexdigest()
    assert metadata['approval_id'] == binding.approval_id
    assert metadata['plan_sha256'] == binding.plan_sha256
    assert metadata['review_sha256'] == binding.review_sha256
    assert metadata['manifest_sha256'] == binding.manifest_sha256
    download = f'{path}/{binding.step_id}/result.csv'
    route[1](handler, http_context, re.fullmatch(route[0], download))
    assert response.pop() == 200 and wire.getvalue() == valid
    assert headers['Content-Disposition'] == 'attachment; filename="result.csv"'
    from geoagent_harness.apps.http.routers.code_artifacts import get_verified_runs

    get_verified_runs(handler, http_context, None)
    status, inventory = response.pop()
    assert status == 200
    assert [(item['run_id'], item['artifact_count']) for item in inventory['runs']] == [(owner.run_id, 2)]

    handler.headers['Sec-Fetch-Site'] = 'cross-site'
    route[1](handler, http_context, re.fullmatch(route[0], download))
    assert response.pop()[0] == 403
    handler.headers.clear()

    with pytest.raises(CodeOutputError, match='No artifact grant'), read(reader.run_id):
        pytest.fail('Unexpected read')
    grant = share_verified_artifact(RunContext(str(tmp_path), run_id=owner.run_id),
                                    binding.step_id, 'result.csv', reader.run_id)
    assert grant.artifact_sha256 == sha256(valid).hexdigest()

    import asyncio
    from mcp.server.fastmcp.exceptions import ToolError
    from geoagent_harness.apps.mcp.server import create_mcp_server

    def mcp_for(run):
        return create_mcp_server(artifact_reader=RunContext(str(tmp_path), run_id=run.run_id, trigger='mcp'))

    async def read_mcp(server, name='result.csv'):
        return await server.call_tool('read_code_artifact', {
            'owner_run_id': owner.run_id, 'step_id': binding.step_id, 'name': name,
        })

    assert all(tool.name != 'read_code_artifact' for tool in asyncio.run(create_mcp_server().list_tools()))
    tool = next(tool for tool in asyncio.run(mcp_for(reader).list_tools()) if tool.name == 'read_code_artifact')
    assert set(tool.inputSchema['properties']) == {'owner_run_id', 'step_id', 'name'}
    blocks = asyncio.run(read_mcp(mcp_for(reader)))
    import json
    mcp_response = json.loads(blocks[0].text)
    assert mcp_response['csv'].encode() == valid and mcp_response['sha256'] == grant.artifact_sha256
    with pytest.raises(ToolError, match='unavailable'):
        asyncio.run(read_mcp(mcp_for(unrelated)))
    with pytest.raises(ToolError, match='unavailable'):
        asyncio.run(read_mcp(mcp_for(reader), 'second.csv'))

    with read(reader.run_id) as file:
        assert file.read() == valid
    with pytest.raises(CodeOutputError, match='No artifact grant'), read(unrelated.run_id):
        pytest.fail('Unexpected read')
    with transaction(tmp_path, write=True) as unit:
        item = step.inputs[0]
        unit.records(COLLECTION).put(path_key(item.path), item.sha256)
    with pytest.raises(ValueError, match='Protected CSV'), read(reader.run_id):
        pytest.fail('Unexpected read')
    with transaction(tmp_path, write=True) as unit:
        unit.records(COLLECTION).delete(path_key(item.path))
    published = outcomes / binding.step_id / 'result.csv'
    published.chmod(0o600)
    published.write_bytes(b'count\n18\n')
    with pytest.raises(CodeOutputError, match='bytes changed'), read(reader.run_id):
        pytest.fail('Unexpected read')
    with pytest.raises(ToolError, match='unavailable'):
        asyncio.run(read_mcp(mcp_for(reader)))
    result = cli.invoke(app, command)
    assert result.exit_code == 2 and result.stdout_bytes == b'' and 'bytes changed' in result.stderr
    route[1](handler, http_context, re.fullmatch(route[0], download))
    assert response.pop()[0] == 404 and wire.getvalue() == valid



@pytest.mark.parametrize('case', ['success', 'invalid', 'cleanup'])
def test_execution_publishes_only_after_cleanup(proposal, tmp_path, monkeypatch, case):
    from contextlib import contextmanager
    from io import BytesIO

    from geoagent_harness.core.policy.code_step import issue_code_step_approval
    from geoagent_harness.task_actions import code_dispatch
    from geoagent_harness.workspaces.code_outputs import CodeOutputError
    from geoagent_harness.workspaces.run_workspace import RunWorkspaceStore
    from geoagent_harness.workspaces.sandbox import code_runtime
    from geoagent_harness.workspaces.sandbox.docker_runtime import WorkerCleanupError

    source = tmp_path / 'data/input/source.csv'
    source.parent.mkdir(parents=True)
    source.write_bytes(b'count\n1\n')
    proposal['inputs'][0]['sha256'] = sha256(source.read_bytes()).hexdigest()
    step = CodeStep.model_validate(proposal)
    plan = WorkflowPlan(summary='Executor fixture', steps=[PlanStep(
        step_id='step_1', skill=CODE_STEP_SKILL, purpose='Executor fixture',
        arguments={'proposal': step.model_dump(mode='json')},
        requires_approval=True, validation_required=True,
    )])
    store = RunWorkspaceStore(tmp_path)
    run = store.create(['source.csv'])
    workspace = store.directory / run.run_id
    image_id = 'sha256:' + 'e' * 64

    from geoagent_harness.contracts.task_context import RunContext
    from geoagent_harness.task_actions.code_artifact_access import code_run_evidence

    def evidence():
        return code_run_evidence(RunContext(str(tmp_path), run_id=run.run_id))

    @contextmanager
    def runtime(image, reviewed, inputs, *, before_start):
        assert image == image_id and reviewed == step and len(inputs) == 1
        assert evidence()['stages'][0]['events'][0]['stage'] == 'prepared'
        before_start()
        live = evidence()['stages'][0]
        assert live['status'] == 'incomplete' and live['events'][-1]['stage'] == 'starting_worker'
        assert list((workspace / 'outcomes').iterdir()) == []
        if case == 'cleanup':
            raise WorkerCleanupError('Cleanup unconfirmed')
        content = b'count\n7\n' if case == 'success' else b'count\ninvalid\n'
        yield BytesIO(len(content).to_bytes(8, 'big') + content)

    monkeypatch.setattr(code_dispatch, 'resolve_code_image', lambda _: image_id)
    monkeypatch.setattr(code_runtime, 'cleaned_code_output', runtime)
    with session(tmp_path, enabled=True):
        scope = dict(project_root=tmp_path, allowed_image=step.image)
        approval, _ = issue_code_step_approval(
            plan, 'step_1', **scope, available_inputs={step.inputs[0].path: step.inputs[0].sha256},
            confirmed_plan_sha256=plan_sha256(plan), confirmed_review_sha256=step.review_sha256(),
            approver='fixture', reason='Fixture review',
        )
        args = dict(**scope, run_id=run.run_id, approval_id=approval.approval_id)
        code_dispatch.bind_code_run(plan, 'step_1', **args)
        if case == 'success':
            record = code_dispatch.execute_approved_code_step(plan, 'step_1', **args)
            assert record.image_id == image_id
            final = evidence()['stages'][0]
            assert final['status'] == 'published' and final['events'][-1]['stage'] == 'verifying_output'
            assert (workspace / 'outcomes/step_1/result.csv').read_bytes() == b'count\n7\n'
        else:
            error = CodeOutputError if case == 'invalid' else WorkerCleanupError
            with pytest.raises(error):
                code_dispatch.execute_approved_code_step(plan, 'step_1', **args)
            assert list((workspace / 'outcomes').iterdir()) == []
            assert (workspace / 'retention/step_1.json').is_file() == (case == 'invalid')
            assert evidence()['stages'][0]['status'] == ('invalid_output' if case == 'invalid'
                                                         else 'cleanup_unconfirmed')


@pytest.mark.parametrize("renew", [False, True])
def test_studio_code_actions_require_review_and_reserve_exact_run(proposal, tmp_path, monkeypatch, renew):
    from contextlib import contextmanager
    from dataclasses import replace
    from io import BytesIO
    from types import SimpleNamespace

    from geoagent_harness.apps.http.context import RESPONSE_SENT
    from geoagent_harness.apps.http.routers.code_steps import post_code_step
    from geoagent_harness.contracts.planning import PlannerResult
    from geoagent_harness.platform.execution_services import execution_services, using_execution_services
    from geoagent_harness.task_actions import code_dispatch
    from geoagent_harness.workspaces.sandbox import code_runtime

    source = tmp_path / 'data/input/source.csv'
    source.parent.mkdir(parents=True)
    source.write_bytes(b'count\n1\n')
    proposal['inputs'][0]['sha256'] = sha256(source.read_bytes()).hexdigest()
    step = CodeStep.model_validate(proposal)
    plan = WorkflowPlan(summary='Studio fixture', steps=[PlanStep(
        step_id='step_1', skill=CODE_STEP_SKILL, purpose='Studio fixture',
        arguments={'proposal': step.model_dump(mode='json')},
        requires_approval=True, validation_required=True,
    )])
    plans = tmp_path / 'plans'
    plans.mkdir()
    (plans / 'fixture.json').write_text(PlannerResult(
        model='fixture', original_request='Review fixture', context_references=[], plan=plan,
    ).model_dump_json())
    timeline = []

    @contextmanager
    def runtime(image, proposal, inputs, *, before_start):
        before_start()
        timeline.append(image)
        data = b'count\n1\n'
        yield BytesIO(len(data).to_bytes(8, 'big') + data)

    monkeypatch.setattr(code_runtime, 'cleaned_code_output', runtime)
    monkeypatch.setattr(code_dispatch, 'resolve_code_image', lambda _: 'sha256:' + 'e' * 64)
    monkeypatch.setenv('ACTIONCHARTER_CODE_WORKER_IMAGE', step.image)
    responses = []
    handler = SimpleNamespace(headers={}, path='/api/v1/code-steps/review',
                              _send=lambda *args: responses.append(args))
    context = SimpleNamespace(project_root=tmp_path)
    body = {'plan_filename': 'fixture.json', 'step_id': 'step_1'}
    review = post_code_step(handler, context, body)
    assert review['proposal']['code'] == step.code and not review['approval_performed']
    digests = {'confirmed_plan_sha256': review['plan_sha256'], 'confirmed_review_sha256': review['review_sha256']}
    authorization = body | digests | {'approver': 'fixture owner', 'reason': 'Reviewed exact step'}
    assert post_code_step(handler, context, authorization) is RESPONSE_SENT
    assert responses.pop()[0] == 409
    services = execution_services()
    timestamp = services.clock.now()
    clock = SimpleNamespace(now=lambda: timestamp, monotonic=services.clock.monotonic)
    with using_execution_services(replace(services, clock=clock)), session(tmp_path, enabled=True):
        reserved = post_code_step(handler, context, authorization)
        assert reserved['approval_performed'] and not reserved['execution_performed']
        assert not timeline
        reopened = post_code_step(handler, context, body)
        assert reopened['run_id'] == reserved['run_id']
        assert reopened['approval_id'] == reserved['approval_id']
        assert not reopened['approval_performed'] and not reopened['execution_performed']
        (plans / 'other.json').write_bytes((plans / 'fixture.json').read_bytes())
        assert 'run_id' not in post_code_step(handler, context, body | {'plan_filename': 'other.json'})

        handler.path = '/api/v1/code-steps/execute'
        execution = body | digests | {key: reserved[key] for key in ('run_id', 'approval_id')}
        from geoagent_harness.task_actions import code_resume
        monkeypatch.setattr(code_resume, 'resolve_code_image', lambda _: 'sha256:' + 'e' * 64)
        handler.path = '/api/v1/code-steps/resume-check'
        assert post_code_step(handler, context, execution)['disposition'] == 'ready_to_start'
        assert not timeline
        workspace = tmp_path / 'workflow-state' / 'runs' / reserved['run_id']
        scratch = workspace / 'process/step_1'
        scratch.mkdir()
        assert post_code_step(handler, context, execution)['disposition'] == 'manual_review_required'
        assert not timeline
        scratch.rmdir()

        source.write_bytes(b'count\n2\n')
        assert post_code_step(handler, context, execution) is RESPONSE_SENT
        assert responses.pop()[0] == 409 and not timeline
        source.write_bytes(b'count\n1\n')
        if renew:
            request = execution | {'approver': 'fixture owner', 'reason': 'Reviewed unchanged reservation'}
            handler.path = '/api/v1/code-steps/renew'
            assert post_code_step(handler, context, request) is RESPONSE_SENT
            assert responses.pop()[0] == 409
            timestamp += timedelta(minutes=31)
            handler.path = '/api/v1/code-steps/resume-check'
            assert post_code_step(handler, context, execution)['disposition'] == 'approval_expired'
            handler.path = '/api/v1/code-steps/execute'
            assert post_code_step(handler, context, execution) is RESPONSE_SENT
            assert responses.pop()[0] == 409 and not timeline
            handler.path = '/api/v1/code-steps/renew'
            scratch.mkdir()
            assert post_code_step(handler, context, request) is RESPONSE_SENT
            assert responses.pop()[0] == 409
            scratch.rmdir()
            renewed = post_code_step(handler, context, request)
            assert renewed['run_id'] == execution['run_id'] and renewed['approval_id'] != execution['approval_id']
            assert not renewed['execution_performed'] and not timeline
            assert post_code_step(handler, context, request) is RESPONSE_SENT
            assert responses.pop()[0] == 409
            execution['approval_id'] = renewed['approval_id']
        handler.path = '/api/v1/code-steps/execute'
        assert post_code_step(handler, context, execution | {'confirmed_review_sha256': 'a' * 64}) is RESPONSE_SENT
        assert responses.pop()[0] == 409 and not timeline
        assert post_code_step(handler, context, execution)['published'] == 1
        assert len(timeline) == 1
        handler.path = '/api/v1/code-steps/resume-check'
        assert post_code_step(handler, context, execution)['disposition'] == 'skip_verified'
        handler.path = '/api/v1/code-steps/review'
        restored = post_code_step(handler, context, body)
        assert restored['run_id'] == reserved['run_id'] and not restored['execution_performed']
        handler.path = '/api/v1/code-steps/resume-check'
        artifact = workspace / 'outcomes/step_1/result.csv'
        artifact.chmod(0o600)
        artifact.write_bytes(b'count\n2\n')
        assert post_code_step(handler, context, execution) is RESPONSE_SENT
        assert responses.pop()[0] == 409 and len(timeline) == 1
        artifact.write_bytes(b'count\n1\n')
        monkeypatch.setattr(code_resume, 'resolve_code_image', lambda _: 'sha256:' + 'f' * 64)
        assert post_code_step(handler, context, execution) is RESPONSE_SENT
        assert responses.pop()[0] == 409 and len(timeline) == 1
        handler.path = '/api/v1/code-steps/execute'
        assert post_code_step(handler, context, execution) is RESPONSE_SENT
        assert responses.pop()[0] == 409 and len(timeline) == 1
        timestamp += timedelta(minutes=31)
        monkeypatch.setattr(code_resume, 'resolve_code_image', lambda _: 'sha256:' + 'e' * 64)
        handler.path = '/api/v1/code-steps/resume-check'
        assert post_code_step(handler, context, execution)['disposition'] == 'completed_approval_expired'
        handler.path = '/api/v1/code-steps/renew'
        assert post_code_step(handler, context, execution | {'approver': 'owner', 'reason': 'recheck'}) is RESPONSE_SENT
        assert responses.pop()[0] == 409 and len(timeline) == 1

    timestamp -= timedelta(minutes=31)
    handler.path = '/api/v1/code-steps/resume-check'
    assert post_code_step(handler, context, execution)['disposition'] == 'completed_approval_expired'
    handler.path = '/api/v1/code-steps/execute'
    assert post_code_step(handler, context, execution) is RESPONSE_SENT
    assert responses.pop()[0] == 409 and len(timeline) == 1


def test_saved_python_proposal_binds_bytes_without_granting_authority(proposal, tmp_path, monkeypatch):
    from geoagent_harness.task_actions import draft_code_step as service
    from geoagent_harness.task_actions.code_step_review import code_step_review

    source = tmp_path / 'data/input/source.csv'
    source.parent.mkdir(parents=True)
    source.write_text('member\nPRIVATE_FIXTURE_VALUE\n')
    monkeypatch.setattr(service, 'resolve_code_image', lambda _: 'sha256:' + 'e' * 64)
    draft = service.PythonDraft(code=proposal['code'], output=proposal['outputs'][0])
    result = service.save_python_proposal(
        tmp_path, 'Summarize counts by group', 'source.csv', draft,
        worker_image=proposal['image'], model='fixture',
    )
    assert not result['execution_performed'] and not result['approval_performed']
    assert not (tmp_path / 'approvals').exists()
    review = code_step_review(tmp_path, result['plan_filename'], 'step_1', worker_image=proposal['image'])
    assert review['proposal']['inputs'][0]['sha256'] == sha256(source.read_bytes()).hexdigest()
    assert review['proposal']['code'] == proposal['code']
    with transaction(tmp_path, write=True) as unit:
        unit.records(COLLECTION).put(path_key('data/input/source.csv'), sha256(source.read_bytes()).hexdigest())
    with pytest.raises(CodeStepPolicyError, match='Protected CSV'):
        service.save_python_proposal(tmp_path, 'Summarize counts by group', 'source.csv', draft,
                                     worker_image=proposal['image'], model='fixture')


@pytest.mark.parametrize('dynamic', [False, True])
def test_code_workflow_waits_for_approval_and_skips_verified_steps(proposal, tmp_path, monkeypatch, dynamic):
    from contextlib import contextmanager
    from io import BytesIO

    from geoagent_harness.core.policy.code_step import code_step_from_plan, issue_code_step_approval
    from geoagent_harness.task_actions import code_dispatch, code_resume
    from geoagent_harness.task_actions.code_workflow_resume import (
        assess_code_workflow, continue_code_workflow, review_code_workflow_artifact_inputs,
    )
    from geoagent_harness.workspaces.code_artifacts import open_code_artifact
    from geoagent_harness.workspaces.code_outputs import CodeOutputError
    from geoagent_harness.workspaces.run_workspace import RunWorkspaceStore
    from geoagent_harness.workspaces.sandbox import code_runtime

    source = tmp_path / 'data/input/source.csv'
    source.parent.mkdir(parents=True)
    source.write_bytes(b'count\n1\n')
    proposal['inputs'][0]['sha256'] = sha256(source.read_bytes()).hexdigest()
    code = CodeStep.model_validate(proposal)
    plan = WorkflowPlan(summary='Two reviewed steps', steps=[
        PlanStep(step_id=key, skill=CODE_STEP_SKILL, purpose='Fixture',
                 arguments={'proposal': code.model_dump(mode='json')},
                 requires_approval=True, validation_required=True, depends_on=parents)
        for key, parents in [('step_1', []), ('step_2', ['step_1'])]
    ])
    store = RunWorkspaceStore(tmp_path)
    manifest = store.create(['source.csv'])
    scope = dict(project_root=tmp_path, run_id=manifest.run_id, allowed_image=code.image)
    approvals = {}
    starts = []
    output = b'count\n7\n'

    @contextmanager
    def worker(_image, _proposal, _inputs, *, before_start):
        before_start()
        if _proposal.artifact_inputs:
            mounted = _inputs[-1]
            assert mounted.reference == _proposal.artifact_inputs[0]
            assert mounted.path.read_bytes() == output and mounted.path.stat().st_mode & 0o777 == 0o444
        starts.append(1)
        yield BytesIO(len(output).to_bytes(8, 'big') + output)

    monkeypatch.setattr(code_runtime, 'cleaned_code_output', worker)
    for action in (code_dispatch, code_resume):
        monkeypatch.setattr(action, 'resolve_code_image', lambda _: 'sha256:' + 'e' * 64)

    def authorize(step):
        receipt, _ = issue_code_step_approval(
            plan, step, project_root=tmp_path, allowed_image=code.image,
            available_inputs={code.inputs[0].path: code.inputs[0].sha256},
            confirmed_plan_sha256=plan_sha256(plan), confirmed_review_sha256=code_step_from_plan(plan, step).review_sha256(),
            approver='fixture owner', reason='Review exact step',
        )
        approvals[step] = receipt.approval_id
        code_dispatch.bind_code_run(plan, step, approval_id=receipt.approval_id, **scope)

    def assess():
        return assess_code_workflow(plan, approvals=approvals, **scope)

    def execute(step):
        return continue_code_workflow(plan, approvals=approvals, expected_step_id=step, **scope)

    with session(tmp_path, enabled=True):
        assert assess()['disposition'] == 'awaiting_approval'
        authorize('step_1')
        with pytest.raises(CodeStepPolicyError, match='next approved'):
            execute('step_2')
        assert not starts
        execute('step_1')
        paused = assess()
        assert paused['verified_step_ids'] == ['step_1']
        assert paused['next_step_id'] == 'step_2' and paused['disposition'] == 'awaiting_approval'
        authorize('step_2')
        assert assess()['disposition'] == 'ready_to_start'
        with pytest.raises(CodeStepPolicyError, match='next approved'):
            execute('step_1')
        first = store.directory / manifest.run_id / 'outcomes/step_1/result.csv'
        first.chmod(0o600)
        first.write_bytes(b'count\n8\n')
        with pytest.raises(CodeOutputError, match='bytes changed'):
            execute('step_2')
        assert len(starts) == 1
        first.write_bytes(output)
        execute('step_2')
        result = assess()
        assert result['verified_step_ids'] == ['step_1', 'step_2']
        assert result['disposition'] == 'completed' and result['next_step_id'] is None
        with pytest.raises(CodeStepPolicyError, match='next approved'):
            execute('step_2')
        assert len(starts) == 2

        paused_run = manifest.run_id
        uninterrupted = store.create(['source.csv'])
        scope['run_id'] = uninterrupted.run_id
        approvals.clear()
        authorize('step_1')
        authorize('step_2')
        execute('step_1')
        execute('step_2')
        for step in ('step_1', 'step_2'):
            first = store.directory / paused_run / 'outcomes' / step / 'result.csv'
            second = store.directory / uninterrupted.run_id / 'outcomes' / step / 'result.csv'
            assert first.read_bytes() == second.read_bytes() == output
        assert len(starts) == 4

        import json

        args = plan.steps[1].arguments
        skipped_rule = {'source_step': 'step_1', 'artifact': 'result.csv',
                        'comparison': 'at_least', 'row_count': 2}
        taken_rule = skipped_rule | {'comparison': 'less_than'}
        consumer = CodeStep.model_validate(code.model_dump(mode='json') | {'artifact_inputs': [{
            'source_step': 'step_1', 'name': 'result.csv', 'sha256': None if dynamic else sha256(output).hexdigest(),
        }]})
        linked_args = {'run_if': taken_rule, 'proposal': consumer.model_dump(mode='json')}
        plan = WorkflowPlan(summary='Reviewed branch fixture', steps=[
            plan.steps[0],
            plan.steps[1].model_copy(update={'arguments': args | {'run_if': skipped_rule}}),
            plan.steps[1].model_copy(update={'step_id': 'step_3', 'arguments': linked_args}),
        ])
        branch_run = store.create(['source.csv'])
        scope['run_id'] = branch_run.run_id
        approvals.clear()
        authorize('step_1')
        execute('step_1')
        decision = assess()
        assert decision['next_step_id'] == 'step_3'
        assert decision['skipped_steps'] == {'step_2': 'row_count_condition_false'}
        assert decision['verified_csv_rows'] == {'step_1': {'result.csv': 1}}
        authorize('step_2')
        if dynamic:
            review = review_code_workflow_artifact_inputs(plan, approvals=approvals, step_id='step_3', **scope)
            assert review['artifact_inputs'][0]['sha256'] == sha256(output).hexdigest()
            assert not review['approval_performed'] and not review['execution_performed']
            with pytest.raises(CodeStepPolicyError, match='Dynamic artifact digests'):
                authorize('step_3')
            approvals.pop('step_3')
            with pytest.raises(CodeStepPolicyError, match='Exact artifact review digest'):
                review_code_workflow_artifact_inputs(
                    plan, approvals=approvals, step_id='step_3',
                    confirmed_artifact_review_sha256='0' * 64, approver='fixture', reason='Review', **scope,
                )
            decision = review_code_workflow_artifact_inputs(
                plan, approvals=approvals, step_id='step_3',
                confirmed_artifact_review_sha256=review['artifact_review_sha256'],
                approver='fixture owner', reason='Review exact artifact', **scope,
            )
            assert decision['approval_performed'] and not decision['execution_performed']
            approvals['step_3'] = decision['approval_id']
        else:
            authorize('step_3')
        with pytest.raises(CodeStepPolicyError, match='next approved'):
            execute('step_2')
        with pytest.raises(CodeStepPolicyError, match='verified workflow continuation'):
            code_dispatch.execute_approved_code_step(plan, 'step_3', approval_id=approvals['step_3'], **scope)
        receipt_file = store.directory / branch_run.run_id / 'outcomes/step_1/promotion.json'
        original_receipt = receipt_file.read_text()
        altered = json.loads(original_receipt)
        altered['outputs'][0]['row_count'] = 2
        receipt_file.write_text(json.dumps(altered))
        with pytest.raises(CodeOutputError, match='row count'):
            execute('step_3')
        receipt_file.write_text(original_receipt)
        assert len(starts) == 5
        published = execute('step_3')
        assert published.artifact_inputs[0].sha256 == sha256(output).hexdigest()
        if dynamic:
            assert published.binding.resolved_artifact_inputs == published.artifact_inputs
            assert consumer.artifact_inputs[0].sha256 is None
        else:
            assert published.artifact_inputs == consumer.artifact_inputs
        assert published.inherited_inputs == code.inputs
        with transaction(tmp_path, write=True) as unit:
            item = code.inputs[0]
            unit.records(COLLECTION).put(path_key(item.path), item.sha256)
        with pytest.raises(ValueError, match='Protected CSV'), open_code_artifact(
            store, branch_run.run_id, 'step_3', 'result.csv', reader_run_id=branch_run.run_id,
        ):
            pytest.fail('Derived CSV must honor later source protection')
        with transaction(tmp_path, write=True) as unit:
            unit.records(COLLECTION).delete(path_key(item.path))
        assert assess()['disposition'] == 'completed'
        assert assess()['verified_step_ids'] == ['step_1', 'step_3']
        assert len(starts) == 6


def test_studio_multi_step_continues_with_verified_artifact_on_same_run(proposal, tmp_path, monkeypatch):
    from contextlib import contextmanager
    from io import BytesIO
    from types import SimpleNamespace

    from geoagent_harness.apps.http.context import RESPONSE_SENT
    from geoagent_harness.apps.http.routers.code_steps import post_code_workflow
    from geoagent_harness.contracts.planning import PlannerResult
    from geoagent_harness.task_actions import code_dispatch, code_resume
    from geoagent_harness.workspaces.sandbox import code_runtime

    data = b'count\n1\n'
    source = tmp_path / 'data/input/source.csv'
    source.parent.mkdir(parents=True)
    source.write_bytes(data)
    proposal['inputs'][0]['sha256'] = sha256(data).hexdigest()
    first = CodeStep.model_validate(proposal)
    second = CodeStep.model_validate(first.model_dump() | {
        'inputs': [], 'artifact_inputs': [{'source_step': 'step_1', 'name': 'result.csv'}],
    })
    plan = WorkflowPlan(summary='Multi-step Studio fixture', steps=[
        PlanStep(step_id=f'step_{i}', skill=CODE_STEP_SKILL, purpose='Check staged data',
                 arguments={'proposal': item.model_dump(mode='json')},
                 requires_approval=True, validation_required=True)
        for i, item in enumerate((first, second), 1)
    ])
    plans = tmp_path / 'plans'
    plans.mkdir()
    (plans / 'multi.json').write_text(PlannerResult(
        model='fixture', original_request='Studio fixture', context_references=[], plan=plan,
    ).model_dump_json())
    starts = []

    @contextmanager
    def worker(_image, code, inputs, *, before_start):
        before_start()
        if code.artifact_inputs:
            assert len(inputs) == 1 and inputs[0].path.read_bytes() == data
        starts.append(code)
        yield BytesIO(len(data).to_bytes(8, 'big') + data)

    monkeypatch.setattr(code_runtime, 'cleaned_code_output', worker)
    monkeypatch.setattr(code_dispatch, 'resolve_code_image', lambda _: 'sha256:' + 'e' * 64)
    monkeypatch.setattr(code_resume, 'resolve_code_image', lambda _: 'sha256:' + 'e' * 64)
    monkeypatch.setenv('ACTIONCHARTER_CODE_WORKER_IMAGE', first.image)
    responses = []
    handler = SimpleNamespace(headers={}, path='/api/v1/code-steps/review',
                              _send=lambda *args: responses.append(args))
    context = SimpleNamespace(project_root=tmp_path)
    selection = {'plan_filename': 'multi.json'}

    def invoke(action, **values):
        return post_code_workflow(handler, context, selection | {'action': action} | values)

    from http.client import HTTPConnection
    import json
    from http.server import ThreadingHTTPServer
    from threading import Thread
    from geoagent_harness.apps.http.server import _handler

    with ThreadingHTTPServer(('127.0.0.1', 0), _handler(tmp_path)) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        connection = HTTPConnection('127.0.0.1', server.server_port, timeout=5)
        try:
            connection.request('POST', '/api/v1/code-steps/review',
                               json.dumps(selection | {'step_id': 'step_1'}),
                               {'Content-Type': 'application/json', 'Origin': 'http://127.0.0.1:5173'})
            response = connection.getresponse()
            assert response.status == 200
            preview = json.loads(response.read())
        finally:
            connection.close()
            server.shutdown()
            thread.join()
    assert preview['kind'] == 'code_workflow' and preview['run_id'] is None
    with session(tmp_path, enabled=True):
        reserved = invoke('reserve')
        run_id = reserved['run_id']
        assert invoke('read')['run_id'] == run_id
        for index in (1, 2):
            target = {'run_id': run_id, 'step_id': f'step_{index}'}
            assert invoke('read')['assessment']['disposition'] == 'awaiting_approval'
            assert invoke('execute', **target) is RESPONSE_SENT
            assert responses.pop()[0] == 409 and len(starts) == index - 1
            view = invoke('review', **target)
            assert view['proposal']['code'] == first.code and not view['approval_performed']
            if index == 2:
                assert view['artifact_inputs'][0]['sha256'] == sha256(data).hexdigest()
            auth = invoke('authorize', **target, confirmed_review_sha256=view['confirmation_sha256'],
                          approver='fixture owner', reason='Reviewed exact step')
            assert auth['approval_performed'] and not auth['execution_performed']
            assert invoke('execute', **target)['published'] == 1
            assert invoke('execute', **target) is RESPONSE_SENT
            assert responses.pop()[0] == 409 and len(starts) == index
        finished = invoke('read')
        assert finished['run_id'] == run_id and finished['assessment']['disposition'] == 'completed'
        assert finished['assessment']['verified_step_ids'] == ['step_1', 'step_2']


@pytest.mark.parametrize('action', ['read', 'reserve', 'review', 'execute'])
def test_studio_workflow_rejects_approval_fields_on_other_actions(tmp_path, action):
    from geoagent_harness.core.policy.code_step import CodeStepPolicyError
    from geoagent_harness.task_actions.studio_code_workflow import studio_code_workflow

    with pytest.raises(CodeStepPolicyError, match='explicit authorize action'):
        studio_code_workflow(
            tmp_path, plan_filename='unopened.json', worker_image='unused',
            action=action, confirmed_review_sha256='a' * 64,
            approver='Fixture operator', reason='Fixture review',
        )
    assert not list(tmp_path.iterdir())
