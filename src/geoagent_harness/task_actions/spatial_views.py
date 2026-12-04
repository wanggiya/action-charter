"""Recorded-run scope and concurrency checks for bounded spatial display."""
from __future__ import annotations
from threading import BoundedSemaphore
from geoagent_harness.workspaces.sandbox.spatial_rendering import SpatialDisplayError, SpatialViewOptions, render_snapshot, raster_view, _png

_VIEW_SLOT = BoundedSemaphore(1)


def _converted_survey(root, record, step):
    import geopandas as gpd
    from hashlib import file_digest
    from geoagent_harness.contracts.errors import InterfaceApiError
    from geoagent_harness.contracts.workflow import Extent
    from geoagent_harness.core.ledger.recipe_evidence import load_recipe_evidence, recipe_evidence_sha256
    from geoagent_harness.data.spatial.skills.inspect_vector.service import MAX_DXF_FEATURES, survey_map_preview
    from geoagent_harness.platform.workspace import runtime_reference_path, runtime_store_path

    envelope = record.get('result') or {}
    outcome = step.get('outcome') or {}
    try:
        evidence = load_recipe_evidence(
            runtime_reference_path(root, envelope['evidence_path']),
            evidence_root=runtime_store_path(root, 'recipe-evidence'),
        )
        if recipe_evidence_sha256(evidence) != envelope['evidence_sha256']:
            raise ValueError('Evidence digest mismatch')
        artifact, = [a for a in evidence.artifacts if a.role == 'output'
                     and a.producer_step_id == step['step_id'] and a.path == outcome['target']]
        path = runtime_reference_path(root, artifact.path)
        if not path.is_relative_to(root / 'data/output') or path.suffix.lower() != '.gpkg':
            raise ValueError('Output escaped the project output root')

        def verify_output():
            if any(path.with_name(path.name + suffix).exists() for suffix in ('-wal', '-journal', '-shm')):
                raise ValueError('Output has active SQLite sidecars')
            if path.stat().st_size != artifact.size_bytes or artifact.size_bytes > 32 * 1024**2:
                raise ValueError('Output size mismatch or preview limit')
            with path.open('rb') as stream:
                if file_digest(stream, 'sha256').hexdigest() != artifact.sha256:
                    raise ValueError('Output digest mismatch')

        verify_output()
        layer = outcome['target_layer']
        frame = gpd.read_file(path, layer=layer, engine='pyogrio', columns=[], rows=MAX_DXF_FEATURES + 1)
        verify_output()
        expected_epsg = step['arguments'].get('source_epsg')
        if len(frame) > MAX_DXF_FEATURES or frame.crs is None or frame.crs.to_epsg() != expected_epsg:
            raise ValueError('Output does not match the reviewed source CRS or preview limit')
        source_crs = frame.crs.to_string()
        display = frame.to_crs(epsg=3857)
        x1, y1, x2, y2 = display.total_bounds
        geometry = survey_map_preview(display, Extent(min_x=x1, min_y=y1, max_x=x2, max_y=y2), display_epsg=3857)
    except (KeyError, OSError, ValueError, RuntimeError) as error:
        raise InterfaceApiError('Verified GeoPackage preview unavailable. Check that the saved output still matches the recorded evidence.') from error
    return {'kind': 'vector', 'layers': [layer], 'layer': layer, 'source_crs': source_crs,
            'display_crs': 'EPSG:3857', 'reprojected': source_crs != 'EPSG:3857', 'spatial_preview': geometry,
            'scope': 'bounded_geometry_sample'}, artifact.path, artifact.sha256


def spatial_result(root, record, request):
    from geoagent_harness.contracts.errors import InterfaceApiError
    from geoagent_harness.workspaces.sandbox.inspection import bounded_read
    if (not request.conversation_id or request.conversation_id != record.get('conversation_id')
            or request.confirmed_plan_sha256 != record.get('plan_sha256')):
        raise InterfaceApiError('Spatial view requires the exact recorded chat and plan')
    step = next((s for s in record['steps'] if s['step_id'] == request.step_id), None)
    if not step or step['status'] not in {'completed', 'validated_success', 'reused_completed'}:
        raise InterfaceApiError('Select a completed spatial inspection')
    options = request.spatial
    skill = 'inspect_vector' if options.mode == 'vector' else 'inspect_raster'
    converted_survey = (skill == 'inspect_vector' and step['skill_id'] == 'convert_vector'
                        and step['status'] == 'validated_success'
                        and (step.get('outcome') or {}).get('source_driver') == 'DXF')
    if step['skill_id'] != skill and not converted_survey:
        raise InterfaceApiError('The requested view does not match this inspector')
    outcome = step.get('outcome') or {}
    digest = outcome.get('source_sha256') or outcome.get('spatial_source_sha256')
    path = step['arguments'].get('path')
    if not converted_survey and (not digest or not path):
        raise InterfaceApiError('This older result has no bounded spatial source binding. Its saved snapshot remains available; run a new inspection to enable verified viewing')
    if not _VIEW_SLOT.acquire(blocking=False):
        raise InterfaceApiError('Another spatial view is being prepared; wait for it before requesting a new read')
    try:
        if converted_survey:
            result, path, digest = _converted_survey(root, record, step)
        elif skill == 'inspect_vector' and outcome.get('driver') == 'DXF':
            from geoagent_harness.data.discovery.input import check_task_input
            from geoagent_harness.data.spatial.skills.inspect_vector.service import (
                GIPUZKOA_TILE_DIGESTS, inspect_vector,
            )
            if digest not in GIPUZKOA_TILE_DIGESTS:
                raise InterfaceApiError('A verified drawing preview is unavailable for this DXF')
            try:
                relative = check_task_input(project_root=root, input_path=path)
                inspection = inspect_vector(root / relative, root / 'data/input',
                                            expected_dxf_digest=digest)
            except ValueError as error:
                raise InterfaceApiError('The recorded DXF is unavailable or unreadable') from error
            if inspection.source_sha256 != digest or not inspection.cad_map_preview:
                raise InterfaceApiError('The DXF no longer matches the recorded drawing')
            result = {'kind': 'vector', 'layers': ['entities'], 'layer': 'entities',
                      'source_crs': None, 'display_crs': None, 'reprojected': False,
                      'spatial_preview': inspection.cad_map_preview, 'scope': 'bounded_geometry_sample'}
        else:
            result = bounded_read(root, action='spatial_view', path=path, source_sha256=digest,
                                  view_options=options.model_dump(mode='json'))
    finally:
        _VIEW_SLOT.release()
    return {**result, 'run_id': record['run_id'], 'plan_sha256': record['plan_sha256'],
            'conversation_id': record['conversation_id'], 'step_id': step['step_id'],
            'source': path, 'source_sha256': digest, 'verified_at_read': True,
            'execution_performed': False, 'approval_performed': False}
