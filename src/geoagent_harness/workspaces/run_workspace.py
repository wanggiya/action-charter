"""Trusted storage for run workspaces. This module does not launch workers."""
from contextlib import ExitStack, contextmanager, nullcontext
from datetime import datetime, timezone
import fcntl
from hashlib import sha256
import os
from pathlib import Path
import re
import stat
from tempfile import TemporaryDirectory
from time import monotonic
from uuid import uuid4

from geoagent_harness.contracts.paths import relative_path
from geoagent_harness.contracts.run_workspace import InputSnapshot, MAX_INPUTS, RunEvent, RunManifest
from geoagent_harness.data.discovery.csv import identity
from geoagent_harness.data.discovery.source import _parent
from geoagent_harness.platform.storage.files import FileJsonRecords
from geoagent_harness.platform.storage.metadata import transaction
from geoagent_harness.platform.storage.protected_sources import COLLECTION, path_key, protected_source_digest
from geoagent_harness.platform.workspace import runtime_store_path

MANIFEST_LIMIT = 512 * 1024


class RunWorkspaceError(ValueError):
    pass


@contextmanager
def _exclusive(directory):
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield fd
    finally:
        os.close(fd)


def _require_unprotected(project, path):
    if path.lower().endswith('.csv') and protected_source_digest(project, path) is not None:
        raise RunWorkspaceError('Protected CSV cannot be staged into a run workspace')


def _snapshot(project, path, directory, remaining_bytes, deadline):
    _require_unprotected(project, path)
    target = directory / sha256(path.encode()).hexdigest()
    digest = sha256()
    size = 0
    with ExitStack() as stack:
        parent, name = _parent(stack, project, path)
        source = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        stack.callback(os.close, source)
        info = os.fstat(source)
        before = identity(info)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > remaining_bytes:
            raise RunWorkspaceError('Input must be a regular file within the remaining snapshot quota')
        with target.open('xb') as output:
            while True:
                if monotonic() > deadline:
                    raise RunWorkspaceError('Input staging deadline exceeded')
                chunk = os.read(source, 65536)
                if not chunk:
                    break
                size += len(chunk)
                if size > info.st_size:
                    raise RunWorkspaceError('Input grew while staging')
                output.write(chunk)
                digest.update(chunk)
            if (size != info.st_size or identity(os.fstat(source)) != before
                    or identity(os.stat(name, dir_fd=parent, follow_symlinks=False)) != before):
                raise RunWorkspaceError('Input changed while staging')
            _require_unprotected(project, path)
            output.flush()
            os.fchmod(output.fileno(), 0o444)
            os.fsync(output.fileno())
    return InputSnapshot(source_path=path, sha256=digest.hexdigest(), size_bytes=size)


class RunWorkspaceStore:
    """Allocate and publish one complete workspace under a per-project quota."""

    def __init__(self, project_root: Path, *, max_runs=128, max_snapshot_bytes=512 * 1024**2):
        if (type(max_runs) is not int or not 0 < max_runs <= 1024
                or type(max_snapshot_bytes) is not int or not 0 < max_snapshot_bytes <= 1024**3):
            raise RunWorkspaceError('Invalid run workspace quota')
        self.project = project_root.resolve(strict=True)
        self.directory = runtime_store_path(self.project, 'workflow-state', 'runs')
        self.max_runs = max_runs
        self.max_snapshot_bytes = max_snapshot_bytes

    def load(self, run_id: str) -> RunManifest:
        if not isinstance(run_id, str) or not re.fullmatch(r'[a-f0-9]{32}', run_id):
            raise RunWorkspaceError('Invalid run ID')
        stored = FileJsonRecords(self.directory / run_id, max_bytes=MANIFEST_LIMIT).read('manifest.json')
        manifest = RunManifest.model_validate(stored)
        if manifest.run_id != run_id:
            raise RunWorkspaceError('Manifest belongs to a different run')
        return manifest

    def create(self, input_paths: list[str]) -> RunManifest:
        if not isinstance(input_paths, list) or len(input_paths) > MAX_INPUTS:
            raise RunWorkspaceError('Use a bounded list of run inputs')
        paths = [relative_path(path, 'input') for path in input_paths]
        if len(paths) != len(set(paths)):
            raise RunWorkspaceError('Duplicate run inputs')
        FileJsonRecords(self.directory, max_bytes=MANIFEST_LIMIT).ensure()
        with _exclusive(self.directory) as directory_fd:
            reserved = 0
            count = 0
            for entry in self.directory.iterdir():
                if re.fullmatch(r'[a-f0-9]{32}', entry.name):
                    count += 1
                    if count >= self.max_runs:
                        raise RunWorkspaceError('Project run workspace quota reached')
                    reserved += self.load(entry.name).input_bytes
            remaining = self.max_snapshot_bytes - reserved
            if remaining < 0:
                raise RunWorkspaceError('Project snapshot quota exceeded')
            run_id = uuid4().hex
            now = datetime.now(timezone.utc)
            events = [RunEvent.build(run_id, sequence=0, event='created', at=now, input_count=len(paths))]
            deadline = monotonic() + 120
            with TemporaryDirectory(prefix='.staging-', dir=self.directory) as staging:
                work = Path(staging) / 'workspace'
                work.mkdir(mode=0o700)
                for name in ('inputs', 'process', 'outcomes'):
                    (work / name).mkdir(mode=0o700)
                for path in paths:
                    snapshot = _snapshot(self.project, path, work / 'inputs', remaining, deadline)
                    remaining -= snapshot.size_bytes
                    events.append(RunEvent.build(run_id, sequence=len(events), event='input_snapshotted',
                                                 at=datetime.now(timezone.utc),
                                                 previous_sha256=events[-1].sha256, snapshot=snapshot))
                manifest = RunManifest(run_id=run_id, events=tuple(events))
                FileJsonRecords(work, max_bytes=MANIFEST_LIMIT, immutable=True).create(
                    'manifest.json', manifest.model_dump_json()
                )
                for folder in (work / 'inputs', work):
                    fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
                    try:
                        os.fsync(fd)
                    finally:
                        os.close(fd)
                csv_keys = [path_key(path) for path in paths if path.lower().endswith('.csv')]
                # Serialize publication with protected-source registration.
                policy = transaction(self.project, write=True) if csv_keys else nullcontext()
                with policy as unit:
                    if unit is not None:
                        protected = unit.records(COLLECTION)
                        if any(protected.get(key) is not None for key in csv_keys):
                            raise RunWorkspaceError('Protected CSV cannot be published into a run workspace')
                    work.rename(self.directory / run_id)
                    os.fsync(directory_fd)
            return manifest
