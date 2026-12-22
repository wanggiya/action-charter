"""Trusted storage for run workspaces. This module does not launch workers."""
from contextlib import ExitStack, contextmanager, nullcontext
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import fcntl
from hashlib import sha256
import os
from pathlib import Path
import re
import shutil
import stat
from tempfile import TemporaryDirectory
from time import monotonic
from uuid import uuid4

from geoagent_harness.contracts.paths import relative_path
from geoagent_harness.contracts.run_workspace import (
    InputSnapshot, MAX_INPUTS, RejectedScratch, RunEvent, RunManifest,
)
from geoagent_harness.data.discovery.csv import identity
from geoagent_harness.data.discovery.source import _parent
from geoagent_harness.platform.storage.files import FileJsonRecords
from geoagent_harness.platform.storage.metadata import transaction
from geoagent_harness.platform.storage.protected_sources import COLLECTION, path_key, protected_source_digest
from geoagent_harness.platform.workspace import runtime_store_path

MANIFEST_LIMIT = 512 * 1024
RETENTION_RECORD_LIMIT = 4096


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


@contextmanager
def _unprotected_publication(project, paths):
    csv_keys = [path_key(path) for path in paths if path.lower().endswith('.csv')]
    # Serialize publication with protected-source registration.
    policy = transaction(project, write=True) if csv_keys else nullcontext()
    with policy as unit:
        if unit is not None:
            protected = unit.records(COLLECTION)
            if any(protected.get(key) is not None for key in csv_keys):
                raise RunWorkspaceError('Protected CSV cannot be published to a run or worker')
        yield


def _snapshot(project, path, directory, remaining_bytes, deadline, checkpoint):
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
                if checkpoint:
                    checkpoint()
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


def _utcnow():
    return datetime.now(timezone.utc)


def _check_rejected_binding(receipt, run_id, step_id, target):
    if (receipt.run_id != run_id or receipt.step_id != step_id
            or not stat.S_ISDIR(target.st_mode)
            or (receipt.device, receipt.inode) != (target.st_dev, target.st_ino)):
        raise RunWorkspaceError('Rejected scratch identity changed')


@dataclass(frozen=True)
class StagedInput:
    snapshot: InputSnapshot
    path: Path


@dataclass(frozen=True)
class PreparedRunStep:
    """Host-side mount candidates for one trusted, validated step."""
    scratch: Path
    inputs: tuple[StagedInput, ...]


def _verify_staged_input(directory_fd, snapshot, deadline, checkpoint):
    fd = os.open(snapshot.filename, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory_fd)
    try:
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or stat.S_IMODE(info.st_mode) != 0o444 or info.st_size != snapshot.size_bytes):
            raise RunWorkspaceError('Staged input identity or permissions changed')
        before = identity(info)
        digest = sha256()
        remaining = snapshot.size_bytes
        while remaining:
            if checkpoint:
                checkpoint()
            if monotonic() > deadline:
                raise RunWorkspaceError('Staged input verification deadline exceeded')
            chunk = os.read(fd, min(65536, remaining))
            if not chunk:
                break
            remaining -= len(chunk)
            digest.update(chunk)
        if (remaining or os.read(fd, 1) or digest.hexdigest() != snapshot.sha256
                or identity(os.fstat(fd)) != before
                or identity(os.stat(snapshot.filename, dir_fd=directory_fd, follow_symlinks=False)) != before):
            raise RunWorkspaceError('Staged input bytes changed')
    finally:
        os.close(fd)


class RunWorkspaceStore:
    """Allocate and publish one complete workspace under a per-project quota."""

    def __init__(self, project_root: Path, *, max_runs=128, max_snapshot_bytes=512 * 1024**2,
                 rejected_retention_days=7, temporary_root: Path | None = None):
        if (type(max_runs) is not int or not 0 < max_runs <= 1024
                or type(max_snapshot_bytes) is not int or not 0 < max_snapshot_bytes <= (2 if temporary_root is not None else 1) * 1024**3):
            raise RunWorkspaceError('Invalid run workspace quota')
        if type(rejected_retention_days) is not int or rejected_retention_days < 1:
            raise RunWorkspaceError('Invalid rejected scratch retention')
        self.rejected_retention = timedelta(days=rejected_retention_days)
        self.project = project_root.resolve(strict=True)
        self.directory = (temporary_root / 'runs' if temporary_root is not None
                          else runtime_store_path(self.project, 'workflow-state', 'runs'))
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

    @contextmanager
    def _step_storage(self, run_id: str, step_id: str):
        if not isinstance(step_id, str) or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}', step_id):
            raise RunWorkspaceError('Invalid step ID')
        manifest = self.load(run_id)
        workspace = self.directory / run_id
        with _exclusive(workspace):
            fd = os.open(workspace / 'process', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                yield fd, FileJsonRecords(workspace / 'retention', max_bytes=RETENTION_RECORD_LIMIT,
                                          immutable=True), manifest
            finally:
                os.close(fd)

    def prepare_step(self, run_id: str, step_id: str, input_paths: list[str], *, checkpoint=None) -> PreparedRunStep:
        """Use only the exact inputs declared by the trusted step adapter."""
        if not isinstance(input_paths, list) or len(input_paths) > MAX_INPUTS:
            raise RunWorkspaceError('Use a bounded list of step inputs')
        requested = [relative_path(path, 'input') for path in input_paths]
        if len(requested) != len(set(requested)):
            raise RunWorkspaceError('Duplicate step inputs')
        with self._step_storage(run_id, step_id) as (process, records, manifest):
            try:
                records.read(f'{step_id}.json')
            except FileNotFoundError:
                pass
            else:
                raise RunWorkspaceError('Rejected step scratch cannot be reused')

            available = {event.snapshot.source_path: event.snapshot for event in manifest.events
                         if event.snapshot is not None}
            if any(path not in available for path in requested):
                raise RunWorkspaceError('Step input was not staged for this run')
            workspace = self.directory / run_id
            directory = workspace / 'inputs'
            deadline = monotonic() + 120
            inputs = []
            fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                for path in requested:
                    _require_unprotected(self.project, path)
                    snapshot = available[path]
                    _verify_staged_input(fd, snapshot, deadline, checkpoint)
                    inputs.append(StagedInput(snapshot, directory / snapshot.filename))
            finally:
                os.close(fd)
            with _unprotected_publication(self.project, requested):
                if checkpoint:
                    checkpoint()
                try:
                    os.mkdir(step_id, mode=0o700, dir_fd=process)
                except FileExistsError as error:
                    raise RunWorkspaceError('Step scratch already exists') from error
                os.fsync(process)
            return PreparedRunStep(workspace / 'process' / step_id, tuple(inputs))

    def recheck_step_inputs(self, run_id: str, inputs: tuple[StagedInput, ...]):
        """Recheck the prepared file identities just before the container starts."""
        manifest = self.load(run_id)
        snapshots = {event.snapshot.source_path: event.snapshot for event in manifest.events
                     if event.snapshot is not None}
        directory = self.directory / run_id / 'inputs'
        deadline = monotonic() + 120
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            for item in inputs:
                snapshot = item.snapshot
                if (snapshots.get(snapshot.source_path) != snapshot
                        or item.path != directory / snapshot.filename):
                    raise RunWorkspaceError('Prepared input identity changed')
                _require_unprotected(self.project, snapshot.source_path)
                _verify_staged_input(fd, snapshot, deadline, None)
        finally:
            os.close(fd)

    def record_rejected_scratch(self, run_id: str, step_id: str) -> RejectedScratch:
        """Record retention only after the trusted runtime confirms the worker stopped."""
        with self._step_storage(run_id, step_id) as (process, records, _):
            target = os.stat(step_id, dir_fd=process, follow_symlinks=False)
            if not stat.S_ISDIR(target.st_mode):
                raise RunWorkspaceError('Rejected scratch must be a private step directory')
            name = f'{step_id}.json'
            try:
                receipt = RejectedScratch.model_validate(records.read(name))
            except FileNotFoundError:
                now = _utcnow()
                receipt = RejectedScratch(run_id=run_id, step_id=step_id, rejected_at=now,
                                          purge_after=now + self.rejected_retention,
                                          device=target.st_dev, inode=target.st_ino)
                records.create(name, receipt.model_dump_json())
                return receipt
            _check_rejected_binding(receipt, run_id, step_id, target)
            return receipt

    def purge_expired_scratch(self, run_id: str, step_id: str) -> bool:
        """Remove one expired rejected step, preserving every other run area."""
        with self._step_storage(run_id, step_id) as (process, records, _):
            try:
                receipt = RejectedScratch.model_validate(records.read(f'{step_id}.json'))
            except FileNotFoundError:
                return False
            if receipt.purge_after > _utcnow():
                return False
            try:
                target = os.stat(step_id, dir_fd=process, follow_symlinks=False)
            except FileNotFoundError:
                return False
            _check_rejected_binding(receipt, run_id, step_id, target)
            if not shutil.rmtree.avoids_symlink_attacks:
                raise RunWorkspaceError('Safe scratch cleanup is unavailable on this host')
            shutil.rmtree(step_id, dir_fd=process)
            os.fsync(process)
            return True

    def create(self, input_paths: list[str], *, checkpoint=None, max_input_bytes: int | None = None) -> RunManifest:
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
                    allowed = remaining if max_input_bytes is None else min(remaining, max_input_bytes)
                    snapshot = _snapshot(self.project, path, work / 'inputs', allowed, deadline, checkpoint)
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
                with _unprotected_publication(self.project, paths):
                    work.rename(self.directory / run_id)
                    os.fsync(directory_fd)
            return manifest
