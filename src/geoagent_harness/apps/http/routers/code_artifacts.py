"""Read-only verified artifacts for the local owner interface."""
from contextlib import ExitStack
from http import HTTPStatus
from shutil import copyfileobj

from geoagent_harness.contracts.task_context import RunContext
from geoagent_harness.platform.storage.contracts import RepositoryError
from geoagent_harness.task_actions.code_artifact_access import code_run_evidence, read_verified_artifact


def get_code_artifacts(handler, context, match):
    if handler.headers.get('Sec-Fetch-Site') == 'cross-site':
        handler._send(HTTPStatus.FORBIDDEN, {'error': 'Request origin is not allowed'})
        return
    run_id, step_id, name = match.groups()
    owner_context = RunContext(str(context.project_root.resolve()), run_id=run_id, trigger='http')
    if step_id is None:
        try:
            evidence = code_run_evidence(owner_context)
        except FileNotFoundError:
            evidence = {'artifacts': [], 'stages': []}
        except (OSError, RepositoryError, ValueError):
            handler._send(HTTPStatus.CONFLICT, {'error': 'Verified artifact evidence is unavailable'})
            return
        handler._send(HTTPStatus.OK, evidence)
        return
    with ExitStack() as resources:
        try:
            artifact = resources.enter_context(read_verified_artifact(owner_context, run_id, step_id, name))
            size = artifact.seek(0, 2)
            artifact.seek(0)
        except (OSError, RepositoryError, ValueError):
            handler._send(HTTPStatus.NOT_FOUND, {'error': 'Verified artifact is unavailable'})
            return
        handler.send_response(HTTPStatus.OK)
        handler.send_header('Content-Type', 'text/csv')
        handler.send_header('Content-Disposition', f'attachment; filename="{name}"')
        handler.send_header('Content-Length', str(size))
        handler.send_header('Cache-Control', 'no-store')
        handler.send_header('X-Content-Type-Options', 'nosniff')
        handler.end_headers()
        try:
            copyfileobj(artifact, handler.wfile, length=65536)
        except (BrokenPipeError, ConnectionResetError):
            pass


def get_verified_runs(handler, context, _match):
    from geoagent_harness.task_actions.code_artifact_access import list_owner_verified_runs

    if handler.headers.get('Sec-Fetch-Site') == 'cross-site':
        handler._send(HTTPStatus.FORBIDDEN, {'error': 'Request origin is not allowed'})
        return
    try:
        runs = list_owner_verified_runs(context.project_root)
    except (OSError, RepositoryError, ValueError):
        handler._send(HTTPStatus.CONFLICT, {'error': 'Verified run inventory is unavailable'})
        return
    handler._send(HTTPStatus.OK, {'runs': runs})
