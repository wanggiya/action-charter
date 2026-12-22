"""Read-only server-sent progress on the local HTTP transport."""
from http import HTTPStatus
import json
from threading import BoundedSemaphore
import time

from geoagent_harness.platform.model_gateway.telemetry import read

_STREAMS = BoundedSemaphore(4)
_STREAM_SECONDS = 60


def _stage(records, submission_id):
    matching = [row for row in records if row.get('submission_id') == submission_id]
    turn = next((row for row in matching if row.get('kind') == 'turn'), {})
    if turn.get('workflow_run_id'):
        return 'run_recorded'
    if turn.get('status') == 'failed' or turn.get('submission_status') == 'failed':
        return 'model_timeout' if turn.get('error_code') == 'model_timeout' else 'planning_failed'
    if turn.get('status') in {'completed', 'interrupted'}:
        return 'request_finished' if turn['status'] == 'completed' else 'planning_failed'
    call = next((row for row in matching if row.get('kind') == 'call' and row.get('status') == 'started'), None)
    if call:
        if call.get('role') == 'planner' and call.get('phase') in {'python_method_selection', 'python_code_draft', 'python_code_correction'}:
            return call['phase']
        return ('waiting_for_correction' if call.get('role') == 'planner'
                and 'correction' in (call.get('phase') or '') else 'waiting_for_model')
    return 'processing' if turn else 'submitting'


def stream_submission_progress(handler, root, conversation_id, submission_id):
    def snapshot():
        stage = _stage(read(root, conversation_id)['records'], submission_id)
        finished = stage in {'run_recorded', 'model_timeout', 'planning_failed', 'request_finished'}
        return stage, {'stage': stage}, finished

    _stream(handler, snapshot)


def stream_workflow_progress(handler, root, run_id):
    from geoagent_harness.task_actions.workflow_runs import workflow_progress_snapshot

    def snapshot():
        value = workflow_progress_snapshot(root, run_id)
        if value is None:
            return None, {'stage': 'unavailable'}, True
        facts, pending = value
        return facts, {'stage': 'updated'}, not pending

    _stream(handler, snapshot)


def _stream(handler, snapshot):
    if not _STREAMS.acquire(blocking=False):
        handler._send(HTTPStatus.SERVICE_UNAVAILABLE, {'error': 'Progress stream capacity reached'})
        return
    try:
        handler.close_connection = True
        handler.send_response(HTTPStatus.OK)
        handler.send_header('Content-Type', 'text/event-stream; charset=utf-8')
        handler.send_header('Cache-Control', 'no-store, no-transform')
        handler.send_header('X-Content-Type-Options', 'nosniff')
        handler.send_header('Connection', 'close')
        handler.end_headers()
        deadline = time.monotonic() + _STREAM_SECONDS
        previous = object()
        while time.monotonic() < deadline:
            version, event, finished = snapshot()
            if version == previous:
                handler.wfile.write(b': heartbeat\n\n')
            else:
                payload = json.dumps(event)
                handler.wfile.write(f'data: {payload}\n\n'.encode())
            handler.wfile.flush()
            if finished:
                break
            previous = version
            time.sleep(1)
    except (ConnectionError, OSError, ValueError):
        # Disconnects and unavailable diagnostics leave the submission untouched.
        pass
    finally:
        _STREAMS.release()
