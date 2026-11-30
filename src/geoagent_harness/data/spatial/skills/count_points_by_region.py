"""Count uniquely assigned point observations within named polygon regions."""

from pathlib import Path

from geoagent_harness.contracts.recipes import CountPointsByRegionArguments
from geoagent_harness.data.discovery.input import check_task_input


def _read_layer(root, path, layer, limit, columns):
    import pyogrio

    source = root / check_task_input(project_root=root, input_path=path)
    drivers = {'.gpkg': 'GPKG', '.geojson': 'GeoJSON'}
    driver = drivers.get(source.suffix.lower())
    if driver is None or source.stat().st_size > 32 * 1024**2:
        raise ValueError('Use a local GeoPackage or GeoJSON no larger than 32 MiB per input.')
    with source.open('rb') as stream:
        header = stream.read(4096)
    if driver == 'GPKG':
        if not header.startswith(b'SQLite format 3\x00'):
            raise ValueError('Expected a GeoPackage container.')
        for suffix in ('-wal', '-shm', '-journal'):
            sidecar = Path(str(source) + suffix)
            if sidecar.exists() or sidecar.is_symlink():
                raise ValueError('Close the GeoPackage before analysis.')
    elif not header.removeprefix(b'\xef\xbb\xbf').lstrip().startswith(b'{'):
        raise ValueError('Expected a GeoJSON document.')
    try:
        if pyogrio.read_info(source, layer=layer)['driver'] != driver:
            raise ValueError('Input does not match its registered vector format.')
        layers = pyogrio.list_layers(source)
        if layer is None and len(layers) != 1:
            raise ValueError('Specify the layer name for each multi-layer input.')
        frame = pyogrio.read_dataframe(source, layer=layer, columns=columns,
                                      max_features=limit + 1)
    except (pyogrio.errors.DataLayerError, pyogrio.errors.DataSourceError) as error:
        raise ValueError('Could not read the requested vector layer.') from error
    if len(frame) > limit:
        raise ValueError(f'Layer exceeds the analysis limit of {limit:,} features.')
    return frame, layer or str(layers[0][0])


def _region_ids(regions, region_key):
    if not len(regions) or region_key not in regions:
        raise ValueError('A nonempty region layer with the selected identifier field is required.')
    if (not regions.geom_type.isin(['Polygon', 'MultiPolygon']).all()
            or regions.geometry.is_empty.any() or not regions.geometry.is_valid.all()):
        raise ValueError('Regions must contain valid, nonempty polygon geometries.')
    raw_ids = regions[region_key]
    if raw_ids.isna().any():
        raise ValueError('Region identifiers must be unique and nonempty.')
    region_ids = raw_ids.map(str)
    if not region_ids.is_unique or any(not value.strip() or len(value.encode("utf-8")) > 60 for value in region_ids):
        raise ValueError('Region identifiers must be unique, nonempty and at most 60 UTF-8 bytes.')
    return region_ids


def count_points_by_region(arguments, project_root):
    from shapely import STRtree
    from geoagent_harness.platform.execution_control import checkpoint

    args = CountPointsByRegionArguments.model_validate(arguments)
    points, point_layer = _read_layer(project_root, args.path, args.point_layer, 50_000, [])
    regions, region_layer = _read_layer(project_root, args.right_path, args.region_layer,
                                        100, [args.region_key])
    if points.crs is None or regions.crs is None or points.crs != regions.crs:
        raise ValueError('Point and region layers must declare the same CRS. Align them before counting.')
    region_ids = _region_ids(regions, args.region_key)

    tree = STRtree(regions.geometry.array)
    counts = [0] * len(regions)
    unassigned = dict(outside=0, boundary=0, ambiguous=0, invalid=0)
    for index, point in enumerate(points.geometry):
        if index % 256 == 0:
            checkpoint()
        if point is None or point.is_empty or point.geom_type != 'Point' or not point.is_valid:
            unassigned['invalid'] += 1
            continue
        candidates = tree.query(point, predicate='covered_by')
        if not len(candidates):
            unassigned['outside'] += 1
        elif len(candidates) > 1:
            unassigned['ambiguous'] += 1
        elif not point.within(tree.geometries[candidates[0]]):
            unassigned['boundary'] += 1
        else:
            counts[candidates[0]] += 1

    assigned = sum(counts)
    if assigned + sum(unassigned.values()) != len(points):
        raise ValueError('Point assignments do not reconcile with the input feature count.')
    return {
        'source': args.path, 'point_layer': point_layer, 'regions': args.right_path,
        'region_layer': region_layer, 'region_key': args.region_key, 'crs': points.crs.to_string(),
        'assignment_rule': 'Count only a point strictly inside exactly one region with no other touching or covering region.',
        'point_count': len(points), 'assigned_count': assigned, 'unassigned': unassigned,
        'region_counts': [{'region': key, 'count': count} for key, count in sorted(zip(region_ids, counts))],
    }
