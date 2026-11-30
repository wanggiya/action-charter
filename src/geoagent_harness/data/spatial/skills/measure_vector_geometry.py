"""Measure standalone vector areas or lengths in an explicitly suitable CRS."""

import math
import re

from geoagent_harness.contracts.recipes import MeasureVectorGeometryArguments
from geoagent_harness.data.spatial.skills.count_points_by_region import _read_layer
from geoagent_harness.platform.execution_control import checkpoint


def supports_planar_measurement(crs, *, equal_area=False):
    if (crs is None or not crs.is_projected or len(crs.axis_info) < 2
            or any(axis.unit_conversion_factor != 1 for axis in crs.axis_info[:2])):
        return False
    if not equal_area:
        return True
    operation = crs.coordinate_operation
    return operation is not None and bool(re.search(r'\bequal[ -]area\b', operation.method_name, re.I))


def measure_vector_geometry(arguments, project_root):
    args = MeasureVectorGeometryArguments.model_validate(arguments)
    frame, layer = _read_layer(project_root, args.path, args.layer, 10_000, [])
    area = args.metric == 'area'
    if not supports_planar_measurement(frame.crs, equal_area=area):
        requirement = 'a recognized equal-area projection' if area else 'a projected CRS'
        raise ValueError(f'This measurement requires {requirement} with metre axes.')
    allowed = {'Polygon', 'MultiPolygon'} if area else {'LineString', 'MultiLineString'}
    values = []
    for geometry in frame.geometry:
        checkpoint()
        if (geometry is None or geometry.is_empty or geometry.geom_type not in allowed
                or not geometry.is_valid):
            raise ValueError(f'{args.metric.capitalize()} requires valid, nonempty {"polygon" if area else "line"} geometries.')
        value = geometry.area if area else geometry.length
        if not math.isfinite(value):
            raise ValueError('Feature measurement exceeds the numeric range.')
        values.append(value)
    try:
        total = math.fsum(values)
    except OverflowError as error:
        raise ValueError('Total measurement exceeds the numeric range.') from error
    scale = 1000 if args.length_unit == 'km' else 1
    return {
        'source': args.path, 'layer': layer, 'metric': args.metric, 'crs': frame.crs.to_string(),
        'unit': 'm²' if area else args.length_unit, 'feature_count': len(values), 'total': total / scale,
        'minimum': min(values) / scale if values else None, 'maximum': max(values) / scale if values else None,
        'measurement_rule': 'Planar XY measurement. Sum of feature measurements, with overlapping or coincident features counted separately.',
    }
