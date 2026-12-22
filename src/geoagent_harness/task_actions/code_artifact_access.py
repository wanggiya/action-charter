"""Artifact access for callers with a trusted application run context."""
from pathlib import Path

from geoagent_harness.contracts.task_context import RunContext
from geoagent_harness.workspaces.code_artifacts import grant_artifact_read, open_code_artifact
from geoagent_harness.workspaces.run_workspace import RunWorkspaceStore


def read_verified_artifact(context: RunContext, owner_run_id: str, step_id: str, name: str):
    store = RunWorkspaceStore(Path(context.project_root))
    return open_code_artifact(store, owner_run_id, step_id, name, reader_run_id=context.run_id)


def share_verified_artifact(context: RunContext, step_id: str, name: str, recipient_run_id: str):
    store = RunWorkspaceStore(Path(context.project_root))
    return grant_artifact_read(store, context.run_id, step_id, name, recipient_run_id)


def list_verified_artifacts(context: RunContext):
    from geoagent_harness.workspaces.code_artifacts import list_run_code_artifacts

    return list_run_code_artifacts(RunWorkspaceStore(Path(context.project_root)), context.run_id)


def code_run_evidence(context: RunContext):
    from geoagent_harness.workspaces.code_progress import list_code_progress

    store = RunWorkspaceStore(Path(context.project_root))
    artifacts = list_verified_artifacts(context)
    stages = list_code_progress(store, context.run_id, {item['step_id'] for item in artifacts})
    return {'artifacts': artifacts, 'stages': stages}


def list_owner_verified_runs(project_root: Path):
    """Bounded inventory for the local owner surface."""
    from itertools import islice
    import re

    from geoagent_harness.platform.storage.contracts import RepositoryError
    from geoagent_harness.workspaces.code_artifacts import list_run_code_artifacts
    from geoagent_harness.workspaces.code_progress import list_code_progress

    store = RunWorkspaceStore(project_root)
    if not store.directory.exists():
        return []
    runs = []
    for entry in islice(store.directory.iterdir(), store.max_runs * 2):
        if not re.fullmatch(r'[a-f0-9]{32}', entry.name):
            continue
        try:
            artifacts = list_run_code_artifacts(store, entry.name)
            stages = list_code_progress(store, entry.name, {item['step_id'] for item in artifacts})
            if artifacts or stages:
                runs.append({'run_id': entry.name, 'recorded_at': store.load(entry.name).events[0].at.isoformat(),
                             'artifact_count': len(artifacts),
                             'status': ', '.join(dict.fromkeys(item['status'] for item in stages)) or 'published'})
        except (OSError, RepositoryError, ValueError):
            continue
    return sorted(runs, key=lambda item: item['recorded_at'], reverse=True)[:32]
