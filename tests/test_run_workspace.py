"""P3-2 workspace publication, lineage and source-policy regressions."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import os

import pytest
from pydantic import ValidationError

from geoagent_harness.contracts.run_workspace import RunManifest
from geoagent_harness.platform.storage.metadata import transaction
from geoagent_harness.platform.storage.protected_sources import COLLECTION, path_key
from geoagent_harness.workspaces.run_workspace import RunWorkspaceError, RunWorkspaceStore


@pytest.fixture
def project(tmp_path):
    source = tmp_path / 'data/input/fixture.csv'
    source.parent.mkdir(parents=True)
    source.write_bytes(b'a,b\n1,2\n')
    return tmp_path, source


def test_workspace_binds_inputs_and_keeps_run_directories_separate(project):
    root, source = project
    store = RunWorkspaceStore(root)
    one = store.create(['fixture.csv'])
    two = store.create(['data/input/fixture.csv'])
    assert one.run_id != two.run_id
    for manifest in (one, two):
        assert store.load(manifest.run_id) == manifest
        location = store.directory / manifest.run_id
        assert location.stat().st_mode & 0o777 == 0o700
        assert {p.name for p in location.iterdir()} == {'inputs', 'process', 'outcomes', 'manifest.json'}
        snapshot = manifest.events[1].snapshot
        copied = location / 'inputs' / snapshot.filename
        assert copied.stat().st_mode & 0o777 == 0o444
        assert copied.read_bytes() == source.read_bytes()
        assert snapshot.sha256 == sha256(source.read_bytes()).hexdigest()
    (store.directory / one.run_id / 'process/private.txt').write_text('first')
    assert not list((store.directory / two.run_id / 'process').iterdir())


def test_manifest_detects_payload_change_and_cannot_move_between_runs(project):
    root, _ = project
    store = RunWorkspaceStore(root)
    manifest = store.create(['fixture.csv'])
    data = manifest.model_dump(mode='json')
    data['events'][1]['snapshot']['size_bytes'] += 1
    with pytest.raises(ValidationError, match='chain'):
        RunManifest.model_validate(data)
    data = manifest.model_dump(mode='json')
    data['events'].pop()
    with pytest.raises(ValidationError, match='chain'):
        RunManifest.model_validate(data)
    other = store.create([])
    target = store.directory / other.run_id / 'manifest.json'
    target.write_text(manifest.model_dump_json())
    with pytest.raises(RunWorkspaceError, match='different run'):
        store.load(other.run_id)


def test_protected_csv_is_refused_before_publication(project):
    root, source = project
    with transaction(root, write=True) as unit:
        unit.records(COLLECTION).put(path_key('fixture.csv'), sha256(source.read_bytes()).hexdigest())
    store = RunWorkspaceStore(root)
    with pytest.raises(RunWorkspaceError, match='Protected CSV'):
        store.create(['fixture.csv'])
    assert not list(store.directory.iterdir())


@pytest.mark.parametrize('name', ['../fixture.csv', 'other.csv', 'link.csv'])
def test_staging_refuses_traversal_symlink_and_hardlink(project, name):
    root, source = project
    outside = root / 'outside.csv'
    outside.write_text('outside\n')
    (source.parent / 'link.csv').symlink_to(outside)
    os.link(outside, source.parent / 'other.csv')
    store = RunWorkspaceStore(root)
    with pytest.raises((OSError, ValueError)):
        store.create([name])
    assert not store.directory.exists() or not list(store.directory.iterdir())


def test_concurrent_runs_share_storage_quota_without_partial_publication(project):
    root, source = project
    size = source.stat().st_size
    store = RunWorkspaceStore(root, max_snapshot_bytes=size)
    def allocate():
        try:
            return store.create(['fixture.csv'])
        except RunWorkspaceError as error:
            assert 'quota' in str(error)
            return None
    with ThreadPoolExecutor(max_workers=2) as workers:
        completed = list(workers.map(lambda _: allocate(), range(2)))
    assert sum(result is not None for result in completed) == 1
    assert len(list(store.directory.iterdir())) == 1
    limited = RunWorkspaceStore(root, max_runs=1)
    with pytest.raises(RunWorkspaceError, match='workspace quota'):
        limited.create([])


def test_protection_registered_during_staging_blocks_publication(project, monkeypatch):
    from geoagent_harness.workspaces import run_workspace

    root, _ = project
    snapshot = run_workspace._snapshot

    def register_after_copy(*args, **kwargs):
        result = snapshot(*args, **kwargs)
        with transaction(root, write=True) as unit:
            unit.records(COLLECTION).put(path_key(result.source_path), result.sha256)
        return result

    monkeypatch.setattr(run_workspace, '_snapshot', register_after_copy)
    store = RunWorkspaceStore(root)
    with pytest.raises(RunWorkspaceError, match='Protected CSV'):
        store.create(['fixture.csv'])
    assert not list(store.directory.iterdir())


def test_rejected_scratch_retention_is_scoped_and_idempotent(project, monkeypatch):
    from datetime import datetime, timedelta, timezone
    from geoagent_harness.workspaces import run_workspace

    root, _ = project
    store = RunWorkspaceStore(root)
    manifest = store.create(['fixture.csv'])
    workspace = store.directory / manifest.run_id
    rejected = workspace / 'process' / 'rejected'
    active = workspace / 'process' / 'active'
    rejected.mkdir()
    active.mkdir()
    (rejected / 'candidate.csv').write_text('rejected')
    outcome = workspace / 'outcomes' / 'verified.csv'
    outcome.write_text('retained')
    start = datetime(2026, 12, 4, tzinfo=timezone.utc)
    monkeypatch.setattr(run_workspace, '_utcnow', lambda: start)
    receipt = store.record_rejected_scratch(manifest.run_id, 'rejected')
    assert receipt.purge_after == start + timedelta(days=7)
    monkeypatch.setattr(run_workspace, '_utcnow', lambda: start + timedelta(days=6))
    assert store.record_rejected_scratch(manifest.run_id, 'rejected') == receipt
    assert not store.purge_expired_scratch(manifest.run_id, 'rejected')
    monkeypatch.setattr(run_workspace, '_utcnow', lambda: receipt.purge_after)
    reopened = RunWorkspaceStore(root)
    assert not reopened.purge_expired_scratch(manifest.run_id, 'active')
    assert reopened.purge_expired_scratch(manifest.run_id, 'rejected')
    assert not reopened.purge_expired_scratch(manifest.run_id, 'rejected')
    assert active.is_dir() and outcome.read_text() == 'retained'
    snapshot = manifest.events[1].snapshot
    assert (workspace / 'inputs' / snapshot.filename).is_file()
    assert store.load(manifest.run_id) == manifest
    assert (workspace / 'retention' / 'rejected.json').is_file()


def test_rejected_scratch_cleanup_refuses_replaced_directory(project, monkeypatch):
    from geoagent_harness.workspaces import run_workspace

    root, _ = project
    store = RunWorkspaceStore(root, rejected_retention_days=1)
    manifest = store.create([])
    location = store.directory / manifest.run_id / 'process' / 'step_1'
    location.mkdir()
    receipt = store.record_rejected_scratch(manifest.run_id, 'step_1')
    location.rename(location.with_name('quarantined'))
    location.mkdir()
    (location / 'active').write_text('keep')
    monkeypatch.setattr(run_workspace, '_utcnow', lambda: receipt.purge_after)
    with pytest.raises(RunWorkspaceError, match='identity changed'):
        store.purge_expired_scratch(manifest.run_id, 'step_1')
    assert (location / 'active').read_text() == 'keep'
    with pytest.raises(RunWorkspaceError, match='Invalid step ID'):
        store.purge_expired_scratch(manifest.run_id, '../step_1')


def test_step_preparation_only_returns_declared_snapshot_and_fresh_scratch(project):
    root, source = project
    second = source.with_name('second.csv')
    second.write_bytes(b'a\n3\n')
    store = RunWorkspaceStore(root)
    manifest = store.create(['fixture.csv', 'second.csv'])
    one = store.prepare_step(manifest.run_id, 'step_1', ['fixture.csv'])
    two = store.prepare_step(manifest.run_id, 'step_2', ['second.csv'])
    assert [item.snapshot.source_path for item in one.inputs] == ['data/input/fixture.csv']
    assert one.inputs[0].path.read_bytes() == source.read_bytes()
    assert two.inputs[0].path.read_bytes() == second.read_bytes()
    assert one.scratch != two.scratch and one.scratch.stat().st_mode & 0o777 == 0o700
    with pytest.raises(RunWorkspaceError, match='already exists'):
        store.prepare_step(manifest.run_id, 'step_1', ['fixture.csv'])
    with pytest.raises(RunWorkspaceError, match='not staged'):
        store.prepare_step(manifest.run_id, 'step_3', ['unstaged.csv'])
    assert not (two.scratch.parent / 'step_3').exists()


def test_step_preparation_refuses_snapshot_tampering_and_newly_protected_inputs(project):
    root, source = project
    store = RunWorkspaceStore(root)
    manifest = store.create(['fixture.csv'])
    snapshot = manifest.events[1].snapshot
    staged = store.directory / manifest.run_id / 'inputs' / snapshot.filename
    staged.chmod(0o644)
    staged.write_bytes(source.read_bytes().replace(b'1,2', b'3,4'))
    staged.chmod(0o444)
    with pytest.raises(RunWorkspaceError, match='bytes changed'):
        store.prepare_step(manifest.run_id, 'step_1', ['fixture.csv'])
    with transaction(root, write=True) as unit:
        unit.records(COLLECTION).put(path_key('fixture.csv'), snapshot.sha256)
    with pytest.raises(RunWorkspaceError, match='Protected CSV'):
        store.prepare_step(manifest.run_id, 'step_1', ['fixture.csv'])
    assert not list((store.directory / manifest.run_id / 'process').iterdir())


def test_purged_step_identity_cannot_be_reallocated(project, monkeypatch):
    from geoagent_harness.workspaces import run_workspace

    root, _ = project
    store = RunWorkspaceStore(root)
    manifest = store.create([])
    prepared = store.prepare_step(manifest.run_id, 'step_1', [])
    receipt = store.record_rejected_scratch(manifest.run_id, 'step_1')
    monkeypatch.setattr(run_workspace, '_utcnow', lambda: receipt.purge_after)
    assert store.purge_expired_scratch(manifest.run_id, 'step_1')
    assert not prepared.scratch.exists()
    with pytest.raises(RunWorkspaceError, match='cannot be reused'):
        store.prepare_step(manifest.run_id, 'step_1', [])
