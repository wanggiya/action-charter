"""Measure planar line length by region without allocating ambiguous segments."""

import math

from geoagent_harness.contracts.recipes import MeasureLinesByRegionArguments
from geoagent_harness.data.spatial.skills.count_points_by_region import _read_layer, _region_ids
from geoagent_harness.data.spatial.skills.measure_vector_geometry import supports_planar_measurement
from geoagent_harness.platform.execution_control import checkpoint


def measure_lines_by_region(arguments, project_root):
    from shapely import STRtree, prepare, union_all
    from shapely.errors import GEOSException

    args = MeasureLinesByRegionArguments.model_validate(arguments)
    lines, line_layer = _read_layer(project_root, args.path, args.line_layer, 20_000, [])
    regions, region_layer = _read_layer(project_root, args.right_path, args.region_layer, 100, [args.region_key])
    crs = lines.crs
    if crs is None or regions.crs is None or crs != regions.crs:
        raise ValueError('Line and region layers must declare the same CRS.')
    if not supports_planar_measurement(crs):
        raise ValueError('Line measurement requires a shared projected CRS with metre axes. Choose a projection suitable for the study area.')
    region_ids = _region_ids(regions, args.region_key)
    tree = STRtree(regions.geometry.array)
    boundaries = [polygon.boundary for polygon in tree.geometries]
    # Partition polygons before clipping lines so independently interpolated
    # line intersections never have to be overlaid against one another.
    unique_regions = []
    shared_polygons = []
    for index, region in enumerate(tree.geometries):
        overlaps = []
        for other_index in tree.query(region, predicate='intersects'):
            if other_index != index:
                overlap = region.intersection(tree.geometries[other_index])
                if overlap.area > 0:
                    overlaps.append(overlap)
                    if other_index > index:
                        shared_polygons.append(overlap)
        unique_regions.append(region.difference(union_all(overlaps)) if overlaps else region)
    shared_tree = STRtree(shared_polygons)
    prepare(unique_regions)
    lengths = [0.0] * len(regions)
    exposed = [0.0] * len(regions)
    mask_tree = None
    exposure_map = None
    if args.mask_layer and not args.mask_path:
        raise ValueError('Specify a mask path when selecting a mask layer.')
    if args.mask_path:
        mask, mask_layer = _read_layer(project_root, args.mask_path, args.mask_layer, 10_000, [])
        if mask.crs != crs:
            raise ValueError('The mask layer must use the same projected CRS as the lines and regions.')
        if (mask.empty or not mask.geom_type.isin(['Polygon', 'MultiPolygon']).all()
                or mask.geometry.is_empty.any() or not mask.geometry.is_valid.all()):
            raise ValueError('The mask must contain valid, nonempty polygon geometries.')
        prepare(mask.geometry.array)
        mask_tree = STRtree(mask.geometry.array)
        from geoagent_harness.data.spatial.skills.line_exposure_map import ExposureMap
        exposure_map = ExposureMap(regions, region_ids)
    outside = boundary = ambiguous = total = 0.0
    try:
        for feature in lines.geometry:
            checkpoint()
            if (feature is None or feature.is_empty or feature.geom_type not in {'LineString', 'MultiLineString'}
                    or not feature.is_valid):
                raise ValueError('Line input must contain valid, nonempty LineString or MultiLineString features.')
            parts = feature.geoms if feature.geom_type == 'MultiLineString' else (feature,)
            for line in parts:
                if not line.is_simple or not math.isfinite(line.length):
                    raise ValueError('Line components must be simple and have finite length.')
                total += line.length
                ids = sorted(tree.query(line, predicate='intersects'))
                if not ids:
                    outside += line.length
                    continue
                on_boundary = union_all([line.intersection(boundaries[index]) for index in ids])
                boundary += on_boundary.length
                interior = line.difference(on_boundary)
                hits = shared_tree.query(interior, predicate='intersects')
                shared_length = interior.intersection(union_all(shared_tree.geometries[hits])).length if len(hits) else 0.0
                ambiguous += shared_length
                allocated_length = shared_length
                for index in ids:
                    region = unique_regions[index]
                    allocated = interior if region.covers(interior) else interior.intersection(region)
                    allocated_length += allocated.length
                    lengths[index] += allocated.length
                    if mask_tree is not None:
                        hits = mask_tree.query(allocated, predicate='intersects')
                        if len(hits):
                            polygon = mask_tree.geometries[hits[0]] if len(hits) == 1 else union_all(mask_tree.geometries[hits])
                            exposed_lines = allocated if polygon.covers(allocated) else allocated.intersection(polygon)
                            exposed[index] += exposed_lines.length
                            exposure_map.add(exposed_lines, exposure_map.exposed)
                remainder = interior.length - allocated_length
                if remainder < -1e-6:
                    raise ValueError('Allocated line length exceeds the input component length.')
                outside += max(0.0, remainder)
    except GEOSException as error:
        raise ValueError('Could not complete the line overlay. Check the input geometries.') from error

    assigned = math.fsum(lengths)
    unassigned = {'outside': outside, 'boundary': boundary, 'ambiguous': ambiguous}
    accounted = math.fsum([assigned, *unassigned.values()])
    if not math.isclose(total, accounted, rel_tol=1e-9, abs_tol=1e-6):
        raise ValueError(f'Measured lengths do not reconcile with the input length (input {total:.6f} m, accounted {accounted:.6f} m).')
    if exposure_map is not None:
        for geometry in lines.geometry:
            checkpoint()
            exposure_map.add(geometry, exposure_map.streets)
    rows = []
    for key, length, masked in sorted(zip(region_ids, lengths, exposed)):
        row = {'region': key, 'metres': length}
        if mask_tree is not None:
            row.update(masked_metres=masked, masked_percent=100 * masked / length if length else None)
        rows.append(row)

    return {
        'source': args.path, 'line_layer': line_layer, 'regions': args.right_path,
        'region_layer': region_layer, 'region_key': args.region_key, 'crs': crs.to_string(),
        'measurement_rule': 'Planar XY length in metres per input line component. Boundary takes precedence over overlap. Coincident input lines are separate observations.',
        'line_count': len(lines), 'total_metres': total, 'assigned_metres': assigned,
        'unassigned_metres': unassigned,
        'region_lengths': rows,
        **({'mask_path': args.mask_path, 'mask_layer': mask_layer,
            'masked_metres': math.fsum(exposed), 'exposure_map': exposure_map.result()} if mask_tree is not None else {}),
    }
