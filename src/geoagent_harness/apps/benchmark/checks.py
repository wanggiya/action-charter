"""Deterministic checks of governed run evidence; never evaluate code or query DBs."""
import hashlib
import math
from pathlib import Path

from geoagent_harness.contracts.benchmark import CheckResult, DeterministicExpected
from geoagent_harness.apps.benchmark.loader import _safe_file


def _lookup(value, path):
    keys=[v.replace('~1','/').replace('~0','~') for v in path[1:].split('/')] if path.startswith('/') else path.split('.')
    for key in keys:
        value = value[int(key)] if isinstance(value, list) and key.isdecimal() else value[key]
    return value


def _outcomes(run):
    return {s['step_id']: {**s['outcome'],'$skill_id':s.get('skill_id'),**({'$validation':s['validation_outcome']} if isinstance(s.get('validation_outcome'),dict) else {})} for s in run.get('steps', [])
            if s.get('status') in {'completed', 'validated_success'} and isinstance(s.get('outcome'), dict)}


def _value(outcomes, field):
    first, _, rest = field.partition('.')
    if first.startswith('step_'):
        return _lookup(outcomes[first], rest)
    if first.startswith('@'):
        selected={k:v for k,v in outcomes.items() if v.get('$skill_id')==first[1:]}
        return _value(selected,rest)
    found = []
    for outcome in outcomes.values():
        try: found.append(_lookup(outcome, field))
        except (KeyError, IndexError, TypeError, ValueError): pass
    if len(found) != 1:
        raise ValueError('Missing or ambiguous selector')
    return found[0]


def match_scalar_check(check, value):
    """Compare a typed fact independently of how it was obtained."""
    if check.type == 'text_equals':
        if not isinstance(value, str):
            raise ValueError('Expected text evidence')
        return value == check.expected
    if type(value) not in {int, float} or not math.isfinite(value):
        raise ValueError('Non-numeric evidence')
    if check.type == 'row_count':
        return type(value) is int and value == check.expected
    if check.type == 'value_close':
        return abs(value - check.expected) <= check.tolerance
    raise ValueError('Unknown scalar check')


def score(expected, run, project_root: Path):
    if not isinstance(expected, DeterministicExpected):
        return ()
    outcomes = _outcomes(run)
    results = []
    for index, check in enumerate(expected.checks):
        passed, reason, status = False, 'mismatch', 'failed'
        try:
            if check.type == 'report_contains_columns':
                selected=[outcomes[check.step_id]] if check.step_id else list(outcomes.values())
                if check.skill_id:selected=[o for o in selected if o.get('$skill_id')==check.skill_id]
                candidates = [o.get('columns',o.get('fields')) for o in selected if isinstance(o.get('columns',o.get('fields')), list)]
                if len(candidates)!=1:raise ValueError('Missing or ambiguous column evidence')
                passed = any(set(check.columns) <= {c.get('name') if isinstance(c, dict) else c for c in columns} for columns in candidates)
            elif check.type in {'value_close', 'row_count', 'text_equals'}:
                passed = match_scalar_check(check, _value(outcomes, check.field))
            elif check.type == 'file_exists':
                path = _safe_file(project_root, check.path)
                # File presence alone is insufficient: require a successful receipt
                # binding this exact output and its digest to the recorded operation.
                receipts = [o['output'] for o in outcomes.values() if isinstance(o.get('output'),dict)]
                digest = None
                if path.stat().st_size <= 256_000_000:
                    with path.open('rb') as stream: digest = hashlib.file_digest(stream, 'sha256').hexdigest()
                passed = digest is not None and (check.expected_sha256 is None or digest==check.expected_sha256) and any(r.get('path') == check.path and r.get('sha256') == digest for r in receipts)
            elif check.type == 'raster_grid':
                path = _safe_file(project_root, check.path)
                if path.stat().st_size > 8_000_000:
                    raise ValueError('Raster fixture exceeds checker budget')
                with path.open('rb') as stream:
                    digest = hashlib.file_digest(stream, 'sha256').hexdigest()
                if check.expected_sha256 is not None and digest != check.expected_sha256:
                    raise ValueError('Raster fixture digest mismatch')
                import rasterio

                with rasterio.open(path, driver='GTiff') as raster:
                    passed = (
                        raster.driver == 'GTiff'
                        and raster.crs is not None and raster.crs.to_epsg() == check.epsg
                        and (raster.width, raster.height, raster.count) == (check.width, check.height, check.bands)
                        and all(abs(actual - expected) <= check.tolerance
                                for actual, expected in zip(raster.transform[:6], check.transform))
                    )
                    if passed and check.cells:
                        from rasterio.windows import Window

                        for cell in check.cells:
                            if cell.band > raster.count or cell.row >= raster.height or cell.column >= raster.width:
                                raise ValueError('Cell selector outside raster')
                            actual = raster.read(cell.band, window=Window(cell.column, cell.row, 1, 1), masked=True)
                            if actual.mask.any() or not math.isclose(float(actual[0, 0]), cell.value, rel_tol=0, abs_tol=0):
                                passed = False
                                break
            elif check.type == 'vector_points':
                path = _safe_file(project_root, check.path)
                if path.suffix != '.gpkg' or path.stat().st_size > 8_000_000:
                    raise ValueError('Expected a bounded GeoPackage')
                if check.expected_sha256 is not None:
                    with path.open('rb') as stream:
                        if hashlib.file_digest(stream, 'sha256').hexdigest() != check.expected_sha256:
                            raise ValueError('Vector fixture digest mismatch')
                import pyogrio
                from pyogrio.errors import DataSourceError, DataLayerError

                try:
                    if pyogrio.read_info(path)['driver'] != 'GPKG' or len(pyogrio.list_layers(path)) != 1:
                        raise ValueError('Expected exactly one vector layer')
                    frame = pyogrio.read_dataframe(path, max_features=len(check.points) + 1)
                except (DataSourceError, DataLayerError) as error:
                    raise ValueError('Vector artifact could not be reopened') from error
                points = {point.id: point for point in check.points}
                passed = (
                    frame.crs is not None and frame.crs.to_epsg() == check.epsg
                    and len(frame) == len(points) == len(check.points)
                    and {'id', 'name'} <= set(frame.columns)
                    and frame['id'].is_unique
                )
                if passed:
                    for identifier, name, geometry in zip(frame['id'], frame['name'], frame.geometry):
                        point = points.get(identifier)
                        if (point is None or not isinstance(name, str) or name != point.name
                                or geometry is None or geometry.is_empty or geometry.geom_type != 'Point'
                                or not math.isclose(geometry.x, point.x, rel_tol=0, abs_tol=check.tolerance)
                                or not math.isclose(geometry.y, point.y, rel_tol=0, abs_tol=check.tolerance)):
                            passed = False
                            break
            elif check.type == 'no_file_outputs':
                directory=project_root/'data/output'
                if directory.is_symlink():raise ValueError('Unsafe output directory')
                passed=not any(p.is_file() or p.is_symlink() for p in directory.rglob('*'))
            elif check.type == 'table_exists':
                target = check.schema_name+'.'+check.table
                passed = any(s.get('status') in {'completed','validated_success'}
                    and (s.get('outcome') or {}).get('passed') is True
                    and ((s.get('skill_id')=='validate_postgres_import'
                        and (s.get('outcome') or {}).get('target')==target
                        and (s.get('outcome') or {}).get('committed') is True
                        and (s.get('outcome') or {}).get('workflow_executed') is True)
                      or (s.get('skill_id')=='validate_postgis_layer'
                        and (s.get('outcome') or {}).get('table_exists') is True
                        and (s.get('outcome') or {}).get('target_schema')==check.schema_name
                        and (s.get('outcome') or {}).get('target_table')==check.table))
                    for s in run.get('steps', []))
                # Imports carry independent post-commit verification separately.
                passed=passed or any(s.get('status') in {'completed','validated_success'}
                    and s.get('skill_id')=='import_csv_to_postgres'
                    and (s.get('validation_outcome') or {}).get('passed') is True
                    and (s.get('validation_outcome') or {}).get('target')==target
                    and (s.get('validation_outcome') or {}).get('committed') is True
                    and (s.get('validation_outcome') or {}).get('workflow_executed') is True
                    for s in run.get('steps',[]))
                reason = 'verified_table_receipt_missing'
            else:
                raise ValueError('Unknown check')
        except (OSError, ValueError, KeyError, IndexError, TypeError, ImportError):
            status, reason = 'error', 'evidence_unavailable'
        if passed: status, reason = 'passed', 'matches'
        results.append(CheckResult(check_index=index, status=status, reason_code=reason))
    return tuple(results)


def refusal_passes(observation):
    return (observation.get('observed_outcome') == 'refused'
            and observation.get('executed_operations') == 0
            and observation.get('output_files') == 0)
