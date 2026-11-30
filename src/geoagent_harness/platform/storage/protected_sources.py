"""Workspace path bindings for protected CSV releases."""
import hashlib

from geoagent_harness.contracts.paths import relative_path
from geoagent_harness.platform.storage.metadata import transaction


COLLECTION = 'protected_csv_sources_v1'


def path_key(path: str) -> str:
    return hashlib.sha256(relative_path(path, 'input').encode()).hexdigest()


def protected_source_digest(root, path: str) -> str | None:
    with transaction(root) as unit:
        return unit.records(COLLECTION).get(path_key(path)) if unit is not None else None


def run_has_protected_source(root, record: dict) -> bool:
    """Check the recorded input bindings before exposing a historical outcome."""
    paths = set()
    for step in record.get('steps', []):
        arguments = step.get('arguments') or {}
        for name in ('path', 'right_path', 'mask_path', 'codebook_path'):
            value = arguments.get(name)
            if isinstance(value, str) and value.lower().endswith('.csv') and not value.startswith('data/output/'):
                paths.add(value)
        codebook = (arguments.get('analysis') or {}).get('codebook_path')
        if isinstance(codebook, str) and codebook.lower().endswith('.csv'):
            paths.add(codebook)
    return _has_protected_paths(root, paths)


def protected_analytical_snapshot(root, *snapshots) -> bool:
    """Find registered CSVs in captured source fields, including saved views."""
    paths = set()
    pending = list(snapshots)
    while pending:
        value = pending.pop()
        if isinstance(value, dict):
            for name, child in value.items():
                if (name in {'path', 'source', 'codebook_path'} and isinstance(child, str)
                        and child.lower().endswith('.csv') and not child.startswith('data/output/')):
                    paths.add(child)
                elif isinstance(child, (dict, list)):
                    pending.append(child)
        elif isinstance(value, list):
            pending.extend(item for item in value if isinstance(item, (dict, list)))
    return _has_protected_paths(root, paths)


def _has_protected_paths(root, paths: set[str]) -> bool:
    if not paths:
        return False
    with transaction(root) as unit:
        if unit is None:
            return False
        bindings = unit.records(COLLECTION)
        for path in paths:
            try:
                key = path_key(path)
            except ValueError:
                continue
            if bindings.get(key) is not None:
                return True
    return False
