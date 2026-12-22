"""The local progress stream emits only stage codes for the requested submission."""
import io
import json
from types import SimpleNamespace

from geoagent_harness.apps.http import progress


def test_progress_stream_filters_submission_and_projects_status(monkeypatch, tmp_path):
    other = {'kind': 'turn', 'submission_id': 'other', 'workflow_run_id': 'private-run'}
    turn = {'kind': 'turn', 'submission_id': 'target', 'status': 'started'}
    call = {
        'kind': 'call', 'submission_id': 'target', 'role': 'planner',
        'phase': 'planner_correction', 'status': 'started', 'model': 'private-model',
    }
    snapshots = iter([
        [other],
        [other, turn, call],
        [other, turn, call],
        [{**turn, 'status': 'failed', 'error_code': 'model_timeout'}],
    ])

    def read(root, chat):
        assert (root, chat) == (tmp_path, 'chat')
        return {'records': next(snapshots)}

    monkeypatch.setattr(progress, 'read', read)
    monkeypatch.setattr(progress.time, 'sleep', lambda _: None)
    stream = io.BytesIO()
    handler = SimpleNamespace(
        send_response=lambda code: None, send_header=lambda name, value: None,
        end_headers=lambda: None, wfile=stream, close_connection=False,
    )
    progress.stream_submission_progress(handler, tmp_path, 'chat', 'target')
    frames = stream.getvalue().decode().splitlines()
    assert handler.close_connection
    assert ': heartbeat' in frames
    assert [json.loads(line.removeprefix('data: ')) for line in frames if line.startswith('data: ')] == [
        {'stage': 'submitting'}, {'stage': 'waiting_for_correction'}, {'stage': 'model_timeout'},
    ]
    assert 'private' not in stream.getvalue().decode()


def test_workflow_stream_emits_invalidation_without_record_contents(monkeypatch, tmp_path):
    from geoagent_harness.task_actions import workflow_runs

    snapshots = iter([
        (('running', 'private source path'), True),
        (('completed', 'private source path'), True),
        (('reviewed', 'private source path'), False),
    ])
    monkeypatch.setattr(workflow_runs, 'workflow_progress_snapshot', lambda root, run: next(snapshots))
    monkeypatch.setattr(progress.time, 'sleep', lambda _: None)
    stream = io.BytesIO()
    handler = SimpleNamespace(
        send_response=lambda code: None, send_header=lambda name, value: None,
        end_headers=lambda: None, wfile=stream,
    )
    progress.stream_workflow_progress(handler, tmp_path, 'fixture')
    assert stream.getvalue() == b'data: {"stage": "updated"}\n\n' * 3


def test_python_submission_progress_reports_each_model_stage():
    from geoagent_harness.apps.http.progress import _stage

    submission = 'a' * 32
    turn = {'kind': 'turn', 'submission_id': submission, 'status': 'started'}
    call = {'kind': 'call', 'submission_id': submission, 'status': 'started', 'role': 'planner'}
    for phase in ('python_method_selection', 'python_code_draft', 'python_code_correction'):
        assert _stage([turn, call | {'phase': phase}], submission) == phase
    assert _stage([turn | {'status': 'failed', 'error_code': 'model_timeout'}, call], submission) == 'model_timeout'
