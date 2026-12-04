"""Run the Phase 2 read-only diabetes acceptance against an installed loopback Ollama model."""
import argparse
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from uuid import uuid4
import csv
import json
import math
import os
import traceback
import shutil

from geoagent_harness.apps.http import server as api
from geoagent_harness.contracts.planning import PlannerResult
from geoagent_harness.platform.model_gateway.client import SharedModelClient
from geoagent_harness.platform.model_settings import ModelSettings
from geoagent_harness.task_actions.conversation import TurnRequest, conversation_turn
from geoagent_harness.task_actions.workflow import WorkflowRequest, prepare_workflow
from geoagent_harness.task_actions.workflow_runs import RunRequest, run_action


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runtime', choices=('docker','local'), default='docker')
    parser.add_argument('--model', default='qwen3:4b-instruct')
    parser.add_argument('--attempts', type=int, choices=range(1, 6), default=5)
    args = parser.parse_args()
    os.environ['ACTIONCHARTER_ANALYTICAL_RUNTIME'] = args.runtime
    repo = Path(__file__).resolve().parents[2]
    source_name = 'data/input/test/diabetic_data.csv'
    profile_message = ('Inspect the full data/input/test/diabetic_data.csv read-only, using data/input/test/IDS_mapping.csv '
                       'as a codebook. Report data quality and recommend fields and one descriptive analysis based on what '
                       'you find. Include your reasons and important limitations. No writes.')
    followup_message = ('Explore data/input/test/diabetic_data.csv using the recorded inspection. Choose a descriptive '
                        'analysis based on the observed fields. Report the evidence and limitations. No writes.')
    with (repo / source_name).open(newline='') as stream:
        source_rows = list(csv.DictReader(stream))

    successes = 0
    for attempt in range(1, args.attempts + 1):
        started = monotonic()
        try:
            with TemporaryDirectory(prefix='actioncharter-p2-hero-') as directory:
                root = Path(directory)
                for name in ('context', 'agents'):
                    shutil.copytree(repo / name, root / name)
                (root / source_name).parent.mkdir(parents=True)
                for name in ('diabetic_data.csv', 'IDS_mapping.csv'):
                    rel = Path('data/input/test') / name
                    shutil.copyfile(repo / rel, root / rel)
                chat = uuid4().hex
                client = SharedModelClient(ModelSettings(
                    base_url='http://127.0.0.1:11434/v1', model=args.model,
                    timeout_seconds=45, max_tokens=1200, reasoning_effort='none',
                ))
                turn = TurnRequest(action='turn', conversation_id=chat, message=profile_message)
                first = conversation_turn(turn, project_root=root, model_client=client)
                proposal = first['planner_result']
                result = PlannerResult.model_validate({k:proposal[k] for k in PlannerResult.model_fields if k in proposal})
                sha = proposal['plan_sha256']
                saved = api.save_interface_reviewed_plan(api.InterfaceReviewedPlanSaveRequest(
                    action='save_reviewed_plan', planner_result=result,
                    confirmed_plan_sha256=sha, allowed_skill_ids=first['allowed_skill_ids']), project_root=root)
                request = WorkflowRequest(action='prepare_workflow', conversation_id=chat,
                                          plan_filename=saved['plan_filename'], confirmed_plan_sha256=sha)
                review = prepare_workflow(request, project_root=root)
                assert not review['write_step_ids'] and not review['approval_required_step_ids']
                workflow = request.model_copy(update={'action':'execute_workflow', 'confirm_execution':True,
                                                       'confirmed_review_sha256':review['review_sha256']})
                run = run_action(RunRequest(action='start', conversation_id=chat, workflow=workflow),
                                 project_root=root, background=False)
                assert run['status']=='completed', run.get('finding')
                outcome = run['steps'][0]['outcome']
                assert outcome['row_count']==len(source_rows)
                assert outcome.get('field_guidance')
                report = run_action(RunRequest(action='report',run_id=run['run_id']),project_root=root)['handoff']['analytical_markdown']
                assert str(len(source_rows)) in report.replace(',','') and 'Suggested statistical fields' in report
                second = conversation_turn(turn.model_copy(update={'message':followup_message,'expected_revision':first['revision']}),
                                           project_root=root, model_client=client)
                analysis = second.get('analytical_session') or {}

                profiles = [o['result'] for o in analysis.get('observations',[]) if o['tool']=='profile_table' and o['result'].get('source_rows')]
                if analysis.get('status') != 'completed':
                    print(json.dumps({'attempt':attempt,'status':'incomplete','failure_code':analysis.get('failure_code'),
                                      'model_calls':analysis.get('model_calls'),'tools':analysis.get('tool_calls'),
                                      'profile_passed':True,'seconds':round(monotonic()-started,2)}),flush=True)
                    continue
                assert analysis.get('model_calls',0)>=1 and profiles, 'No model-driven full-source calculation'
                for profile in profiles:
                    assert profile['source_rows'] == len(source_rows)
                    query = profile['request']
                    assert not query.get('filters')
                    missing = query.get('missing_values') or {}
                    for key, count in (profile.get('distinct_counts') or {}).items():
                        absent = {'', *missing.get(key, [])}
                        assert count == len({r[key] for r in source_rows if r[key] not in absent}), f'distinct count: {key}'
                    grouped = query.get('group_by') or []
                    if grouped:
                        expected = Counter(tuple(r[key] for key in grouped) for r in source_rows)
                        for row in profile['groups']:
                            assert row['row_count'] == expected[tuple(row[key] for key in grouped)]
                    for item in profile.get('profiles', []):
                        key, stats = item['name'], item.get('numeric')
                        if key not in query.get('numeric_columns', []) or stats is None:
                            continue
                        values = []
                        absent = {'', *missing.get(key, [])}
                        for row in source_rows:
                            if row[key] in absent:
                                continue
                            try:
                                value = float(row[key])
                            except ValueError:
                                continue
                            if math.isfinite(value):
                                values.append(value)
                        if values:
                            assert math.isclose(stats['mean'], math.fsum(values)/len(values), rel_tol=1e-10)
                assert not any(path.is_file() for path in (root/'data/output').rglob('*'))
                successes += 1
                print(json.dumps({'attempt':attempt,'status':'completed','rows':len(source_rows),
                                  'model_calls':analysis['model_calls'],'tools':analysis['tool_calls'],
                                  'seconds':round(monotonic()-started,2)}),flush=True)
        except Exception as error:
            print(json.dumps({'attempt':attempt,'status':'incomplete','error_type':type(error).__name__,'check':traceback.extract_tb(error.__traceback__)[-1].lineno,
                              'seconds':round(monotonic()-started,2)}),flush=True)

    print(json.dumps({'completed':successes,'attempts':args.attempts,'model':args.model,'runtime':args.runtime,
                      'gate_met':successes>=4 if args.attempts==5 else None}),flush=True)


if __name__ == '__main__':
    main()
