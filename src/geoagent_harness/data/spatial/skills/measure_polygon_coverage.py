"""Measure the area of each region covered by a union of polygons."""

import math

from geoagent_harness.contracts.recipes import MeasurePolygonCoverageArguments
from geoagent_harness.data.spatial.skills.count_points_by_region import _read_layer, _region_ids
from geoagent_harness.data.spatial.skills.measure_vector_geometry import supports_planar_measurement
from geoagent_harness.platform.execution_control import checkpoint


def measure_polygon_coverage(arguments, project_root):
    from shapely import union_all
    from shapely.errors import GEOSException

    args = MeasurePolygonCoverageArguments.model_validate(arguments)
    zones, zone_layer = _read_layer(project_root, args.path, args.zone_layer, 1_000, [])
    regions, region_layer = _read_layer(project_root, args.right_path, args.region_layer, 100, [args.region_key])
    crs = regions.crs
    if crs is None or zones.crs is None or crs != zones.crs:
        raise ValueError('Zone and region layers must declare the same CRS.')
    if not supports_planar_measurement(crs, equal_area=True):
        raise ValueError('Polygon coverage requires a shared recognized equal-area projection with metre axes.')
    region_ids = _region_ids(regions, args.region_key)
    if (not zones.geom_type.isin(['Polygon', 'MultiPolygon']).all()
            or zones.geometry.is_empty.any() or not zones.geometry.is_valid.all()):
        raise ValueError('Zones must contain valid, nonempty polygon geometries.')

    rows = []
    try:
        checkpoint()
        coverage = union_all(zones.geometry.array)
        for region, geometry in zip(region_ids, regions.geometry):
            checkpoint()
            total = geometry.area
            covered = geometry.intersection(coverage).area
            if (not math.isfinite(total) or total <= 0 or not math.isfinite(covered)
                    or covered < 0 or (covered > total and not math.isclose(covered, total, rel_tol=1e-9))):
                raise ValueError('Coverage exceeds the region area or the region area is invalid.')
            covered = min(covered, total)
            rows.append({'region': region, 'total_m2': total, 'covered_m2': covered,
                         'covered_percent': 100 * (covered / total)})
    except GEOSException as error:
        raise ValueError('Could not complete the polygon overlay. Check the input geometries.') from error

    return {
        'source': args.path, 'zone_layer': zone_layer, 'regions': args.right_path,
        'region_layer': region_layer, 'region_key': args.region_key, 'crs': crs.to_string(),
        'measurement_rule': 'Union the zones before intersecting each region. Areas are planar square metres. Regions are measured independently and overlapping regions should not be summed.',
        'zone_count': len(zones), 'region_coverage': sorted(rows, key=lambda row: row['region']),
    }
