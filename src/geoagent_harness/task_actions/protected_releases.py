"""Store the protected public projection for one source digest."""
import json
import re

from geoagent_harness.data.tabular.suppression import build_group_release
from geoagent_harness.platform.storage.metadata import transaction
from geoagent_harness.platform.storage.protected_sources import COLLECTION, path_key, protected_source_digest


_COLLECTION = 'protected_group_releases_v1'


def _source_key(source_sha256: str) -> str:
    if not re.fullmatch(r'[0-9a-f]{64}', source_sha256):
        raise ValueError('Supply a lowercase SHA-256 source digest')
    return source_sha256


def record_release(root, source_sha256: str, partition: dict, *, minimum: int = 11) -> dict:
    key = _source_key(source_sha256)
    release = {'source_sha256': key, **build_group_release(partition, minimum=minimum)}
    return _save(root, release)


def record_csv_release(root, path: str, fields: list[str], *, minimum: int = 11) -> dict:
    """Compute one fixed partition from a bounded, verified full CSV read."""
    from pathlib import PurePosixPath

    from geoagent_harness.contracts.paths import relative_path
    from geoagent_harness.data.tabular.analytical_service import profile_table

    path = relative_path(path, 'input')
    if PurePosixPath(path).suffix.lower() != '.csv':
        raise ValueError('Protected group counting requires a CSV source')
    build_group_release({'group_by': fields, 'cells': []}, minimum=minimum)
    if protected_source_digest(root, path) is not None:
        raise ValueError('A protected release is already recorded for this source path')
    outcome = profile_table(root, path, {'group_by': fields, 'profile_columns': fields})
    analysis = outcome['table_analysis']
    cells = [{'key': [row[field] for field in fields], 'row_count': row['row_count']}
             for row in analysis['groups']]
    if sum(cell['row_count'] for cell in cells) != outcome['row_count']:
        raise ValueError('The group counts do not cover the complete CSV')
    release = {
        'source_sha256': _source_key(outcome['source_sha256']),
        'source_binding': 'verified_full_csv',
        **build_group_release({'group_by': fields, 'cells': cells}, minimum=minimum),
    }
    return _save(root, release, path=path)


def _save(root, release: dict, *, path: str | None = None) -> dict:
    key = release['source_sha256']
    encoded = json.dumps(release, sort_keys=True, separators=(',', ':'), allow_nan=False)
    with transaction(root, write=True) as unit:
        if path is not None:
            bindings = unit.records(COLLECTION)
            binding_key = path_key(path)
            if bindings.get(binding_key) is not None:
                raise ValueError('A protected release is already recorded for this source path')
            bindings.put(binding_key, key)
        records = unit.records(_COLLECTION)
        stored = records.get(key)
        if stored is None:
            records.put(key, encoded)
        elif stored != encoded:
            raise ValueError('A different protected release is already recorded for this source')
    return release


def read_release(root, source_sha256: str, *, verified_only: bool = False) -> dict:
    key = _source_key(source_sha256)
    with transaction(root) as unit:
        stored = unit.records(_COLLECTION).get(key) if unit is not None else None
    if stored is None:
        raise ValueError('No protected release is recorded for this source')
    value = json.loads(stored)
    if value.get('source_sha256') != key or value.get('schema_version') != 'protected-group-counts-v1':
        raise ValueError('Protected release record does not match the requested source')
    if verified_only and value.get('source_binding') != 'verified_full_csv':
        raise ValueError('No verified protected release is recorded for this source')
    if value.get('status') == 'withheld':
        return {key: value[key] for key in ('schema_version', 'source_sha256', 'group_by',
                                            'minimum_cell_size', 'status', 'source_binding')
                if key in value} | {'groups': [], 'denominator': None}
    return value


def planner_release_summary(root, paths: list[str]) -> str | None:
    """Answer a registered-source request from the public projection alone."""
    lines = []
    for path in dict.fromkeys(paths):
        if not path.lower().endswith('.csv'):
            continue
        digest = protected_source_digest(root, path)
        if digest is None:
            continue
        release = read_release(root, digest, verified_only=True)
        threshold = release['minimum_cell_size']
        if release['status'] == 'withheld':
            lines.append(f'Withheld under the small-cell rule. Minimum cell size is {threshold}.')
        else:
            preview = release['groups'][:8]
            lines.append(f"Saved protected group counts by {', '.join(release['group_by'])}. "
                         f"Minimum cell size is {threshold}. Total rows: {release['denominator']}.")
            for group in preview:
                label = ' / '.join(group['key'])
                share = group['proportion']
                percent = 'share unavailable' if share is None else f'{share:.2%}'
                lines.append(f"{label}: {group['row_count']} rows ({percent}).")
            if len(preview) < len(release['groups']):
                lines.append('Open the saved release for the full breakdown.')
        lines.append(f'Open Data → Protected group counts with source SHA-256 {digest}.')
    if not lines:
        return None
    return '\n'.join(lines)[:8000]
