"""Run the Phase 2 read-only diabetes acceptance against an installed loopback Ollama model."""
import argparse
from collections import Counter
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.request import Request, urlopen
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
from geoagent_harness.contracts.redaction import redact_text
from geoagent_harness.platform.model_gateway.client import SharedModelClient
from geoagent_harness.platform.model_settings import ModelSettings
from geoagent_harness.task_actions.conversation import TurnRequest, conversation_turn
from geoagent_harness.task_actions.workflow import WorkflowRequest, prepare_workflow
from geoagent_harness.task_actions.workflow_runs import RunRequest, run_action


def submit_http_turn(turn, root):
    """Use the same conversation endpoint as Studio with a disposable project."""
    with ThreadingHTTPServer(('127.0.0.1', 0), api._handler(root)) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            request = Request(
                f'http://127.0.0.1:{server.server_port}/api/v1/planner/submit',
                data=json.dumps({'action': 'submit', 'submission_id': uuid4().hex,
                                 'conversation_id': turn.conversation_id, 'inspect_on_send': False,
                                 'turn': turn.model_dump(mode='json')}).encode(),
                headers={'Content-Type': 'application/json', 'Origin': 'http://127.0.0.1:5173'},
            )
            with urlopen(request, timeout=120) as response:

                envelope = json.load(response)
                if envelope['conversation'] is None:
                    raise RuntimeError(envelope['submission']['finding'])
                return envelope['conversation']
        finally:
            server.shutdown()
            thread.join()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runtime', choices=('docker','local'), default='docker')
    parser.add_argument('--model', default='qwen3:4b-instruct')
    parser.add_argument('--attempts', type=int, choices=range(1, 6), default=5)
    parser.add_argument('--data-dir', type=Path,
                        help='Directory containing diabetic_data.csv and IDS_mapping.csv')
    parser.add_argument('--http-turns', action='store_true',
                        help='Submit conversation turns through Studio’s HTTP endpoint')
    args = parser.parse_args()
    if args.http_turns:
        os.environ.update(MODEL_BASE_URL='http://127.0.0.1:11434/v1', MODEL_NAME=args.model,
                          MODEL_TIMEOUT_SECONDS='45', MODEL_MAX_TOKENS='1200',
                          MODEL_REASONING_EFFORT='none')
    os.environ['ACTIONCHARTER_ANALYTICAL_RUNTIME'] = args.runtime
    repo = Path(__file__).resolve().parents[2]
    source_name = 'data/input/test/diabetic_data.csv'
    profile_message = ('Inspect the full data/input/test/diabetic_data.csv read-only, using data/input/test/IDS_mapping.csv '
                       'as a codebook. Report data quality and recommend fields and one descriptive analysis based on what '
                       'you find. Include your reasons and important limitations. No writes.')
    followup_message = ('Explore data/input/test/diabetic_data.csv using the recorded inspection. Choose a descriptive '
                        'analysis based on the observed fields. Report the evidence and limitations. No writes.')
    data_dir = args.data_dir or (repo / 'data/input/test')
    with (data_dir / 'diabetic_data.csv').open(newline='') as stream:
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
                    shutil.copyfile(data_dir / name, root / rel)
                chat = uuid4().hex
                client = SharedModelClient(ModelSettings(
                    base_url='http://127.0.0.1:11434/v1', model=args.model,
                    timeout_seconds=45, max_tokens=1200, reasoning_effort='none',
                ))
                turn = TurnRequest(action='turn', conversation_id=chat, message=profile_message)
                def submit(request):
                    if args.http_turns:
                        return submit_http_turn(request, root)
                    return conversation_turn(request, project_root=root, model_client=client)

                first = submit(turn)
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
                second = submit(turn.model_copy(update={'message':followup_message,'expected_revision':first['revision']}))
                analysis = second.get('analytical_session') or {}

                profiles = [o['result'] for o in analysis.get('observations',[]) if o['tool']=='profile_table' and o['result'].get('source_rows')]
                if analysis.get('status') != 'completed':
                    print(json.dumps({'attempt':attempt,'status':'incomplete','failure_code':analysis.get('failure_code'),
                                      'model_calls':analysis.get('model_calls'),'tools':analysis.get('tool_calls'),
                                      'profile_passed':True,
                                      'recorded_findings':[redact_text(item['result']['error'])[:500]
                                                           for item in analysis.get('observations', [])
                                                           if item.get('result', {}).get('error')],
                                      'seconds':round(monotonic()-started,2)}),flush=True)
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
