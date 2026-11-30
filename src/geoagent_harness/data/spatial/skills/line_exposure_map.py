"""Bounded projected display geometry for a recorded line exposure result."""

import math


class ExposureMap:
    width = 760
    height = 500
    max_points = 15_000

    def __init__(self, regions, ids):
        west, south, east, north = regions.total_bounds
        self.scale = min(700 / (east - west), 410 / (north - south))
        self.west, self.north = west, north
        self.crs_wkt = regions.crs.to_wkt(version="WKT1_GDAL") if regions.crs.to_epsg() else None
        self.count = 0
        self.truncated = False
        self.boundaries = []
        self.streets = []
        self.exposed = []
        self.labels = []
        for key, polygon in zip(ids, regions.geometry):
            self.add(polygon.boundary, self.boundaries)
            point = polygon.representative_point()
            self.labels.append([key, *self.pixel(point.x, point.y)])

    def pixel(self, x, y):
        return round(30 + (x - self.west) * self.scale), round(35 + (self.north - y) * self.scale)

    def add(self, geometry, paths):
        if geometry.is_empty:
            return
        if geometry.geom_type == 'LineString':
            points = []
            for x, y, *_ in geometry.simplify(0.45 / self.scale).coords:
                point = self.pixel(x, y)
                if not points or points[-1] != point:
                    points.append(point)
            if self.count + len(points) > self.max_points:
                self.truncated = True
            elif len(points) > 1:
                self.count += len(points)
                paths.append([coordinate for point in points for coordinate in point])
        elif hasattr(geometry, 'geoms'):
            for part in geometry.geoms:
                self.add(part, paths)

    def result(self):
        metres = 10 ** math.floor(math.log10(140 / self.scale))
        result = {
            'width': self.width, 'height': self.height,
            'boundaries': self.boundaries, 'streets': self.streets, 'exposed': self.exposed,
            'labels': self.labels, 'scale_metres': metres, 'scale_pixels': round(metres * self.scale),
            'truncated': self.truncated,
        }
        if self.crs_wkt and len(self.crs_wkt) <= 8_000:
            result['georeference'] = {
                'west': float(self.west), 'north': float(self.north),
                'pixels_per_metre': float(self.scale), 'crs_wkt': self.crs_wkt,
            }
        return result
