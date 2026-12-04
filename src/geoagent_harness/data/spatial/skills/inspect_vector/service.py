"""Deterministic vector metadata inspection with a strict path boundary."""

from __future__ import annotations

from hashlib import file_digest
from pathlib import Path

import geopandas as gpd
import pyogrio

from geoagent_harness.contracts.inspection_formats import INSPECTOR_SUFFIXES
from geoagent_harness.contracts.workflow import Extent, FieldInfo, InspectVectorResult, VectorLayerInfo

ALLOWED_EXTENSIONS = set(INSPECTOR_SUFFIXES["inspect_vector"])
MAX_DXF_BYTES = 32 * 1024**2
MAX_DXF_FEATURES = 50_000
GIPUZKOA_TILE_DIGESTS = frozenset({
    "6c039800e6aa45e9c82f4a7d95266e8d38f0fe5266dba93450ca4016bd6f9b92",
    "bfbeae6ff5a84defac0b98c71de7cd3cc51ede600eb73ed897b2097a18455158",
})


def _dxf_digest(path: Path) -> str:
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def _survey_crs(digest: str, extent: Extent | None) -> dict | None:
    if digest not in GIPUZKOA_TILE_DIGESTS or extent is None:
        return None
    bounds = (extent.min_x, extent.min_y, extent.max_x, extent.max_y)
    if bounds != (535000, 4755000, 540000, 4760000):
        return None
    from pyproj import Transformer
    west, south, east, north = Transformer.from_crs(
        25830, 4326, always_xy=True
    ).transform_bounds(*bounds, errcheck=True)
    return {
        "candidate": "EPSG:25830",
        "name": "ETRS89 / UTM zone 30N",
        "status": "unconfirmed",
        "source_url": "https://b5m.gipuzkoa.eus/web5000/en/file-downloads",
        "reason": "The drawing SHA-256 matches an official Gipuzkoa JPII download. "
                  "Its extent matches the recorded 5 × 5 km reference tile.",
        "candidate_wgs84_bounds": [round(value, 6) for value in (west, south, east, north)],
    }


def survey_map_preview(frame, extent: Extent, *, display_epsg: int = 25830) -> dict:
    """Fit a bounded, simplified line sample in a projected coordinate grid."""
    from math import isfinite
    from pyproj import CRS

    width = extent.max_x - extent.min_x
    height = extent.max_y - extent.min_y
    if not all(isfinite(value) for value in (extent.min_x, extent.min_y, extent.max_x, extent.max_y)):
        raise ValueError('Drawing extent is not finite')
    pixels_per_metre = min(700 / max(width, 1), 430 / max(height, 1))
    right = 30 + max(1, round(width * pixels_per_metre))
    bottom = 35 + max(1, round(height * pixels_per_metre))
    paths = []
    vertices = 0
    # Spread the preview across the drawing instead of taking the initial CAD layer.
    lines = frame.geometry[frame.geometry.geom_type.isin({'LineString', 'MultiLineString'})]
    stride = max(1, len(lines) // 96)
    for geometry in lines.iloc[::stride]:
        if geometry.is_empty:
            continue
        simplified = geometry.simplify(0.6 / pixels_per_metre)
        parts = simplified.geoms if simplified.geom_type == 'MultiLineString' else (simplified,)
        for part in parts:
            coordinates = part.coords
            if not 2 <= len(coordinates) <= 440 - vertices:
                continue
            path = []
            for x, y, *_ in coordinates:
                if not (isfinite(x) and isfinite(y)):
                    break
                path.extend((round(30 + (x - extent.min_x) * pixels_per_metre),
                             round(35 + (extent.max_y - y) * pixels_per_metre)))
            else:
                paths.append(path)
                vertices += len(path) // 2
    return {
        'width': 760, 'height': 500,
        'boundaries': [[30, 35, right, 35, right, bottom, 30, bottom, 30, 35]],
        'streets': paths, 'exposed': [], 'labels': [],
        'scale_metres': 80 / pixels_per_metre, 'scale_pixels': 80, 'truncated': True,
        'georeference': {
            'west': extent.min_x, 'north': extent.max_y,
            'pixels_per_metre': pixels_per_metre,
            'crs_wkt': CRS.from_epsg(display_epsg).to_wkt(version='WKT1_GDAL'),
        },
    }


class InspectVectorError(ValueError):
    """A safe, user-facing inspection failure."""


def _resolve_approved_path(path: Path, input_root: Path) -> tuple[Path, Path]:
    root = input_root.resolve(strict=True)
    candidate = path if path.is_absolute() else Path.cwd() / path

    try:
        resolved = candidate.resolve(strict=True)
    except FileNotFoundError as exc:
        raise InspectVectorError(f"input does not exist: {path}") from exc

    if not resolved.is_file():
        raise InspectVectorError(f"input is not a file: {path}")

    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise InspectVectorError(
            f"input must be inside the approved root: {input_root}"
        ) from exc

    if resolved.suffix.lower() not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise InspectVectorError(f"unsupported extension; allowed: {allowed}")

    return resolved, root


def _crs_text(frame: gpd.GeoDataFrame) -> str | None:
    if frame.crs is None:
        return None
    authority = frame.crs.to_authority()
    return f"{authority[0]}:{authority[1]}" if authority else frame.crs.to_string()


def _geometry_type(frame: gpd.GeoDataFrame) -> str:
    types = sorted(str(value) for value in frame.geom_type.dropna().unique())
    if not types:
        return "Unknown"
    return types[0] if len(types) == 1 else f"Mixed({','.join(types)})"


def _extent(frame: gpd.GeoDataFrame) -> Extent | None:
    if frame.empty or frame.geometry.dropna().empty:
        return None
    min_x, min_y, max_x, max_y = (float(value) for value in frame.total_bounds)
    return Extent(min_x=min_x, min_y=min_y, max_x=max_x, max_y=max_y)


def inspect_vector(path: Path, input_root: Path = Path("data/input"), *,
                   expected_dxf_digest: str | None = None) -> InspectVectorResult:
    """Inspect GeoJSON, GeoPackage, Shapefile, or DXF metadata.

    The function accepts paths only within ``input_root``. It calls Python
    geospatial libraries directly and never evaluates a command or shell text.
    """
    try:
        resolved, root = _resolve_approved_path(path, input_root)
        is_dxf = resolved.suffix.lower() == ".dxf"
        if expected_dxf_digest and not is_dxf:
            raise InspectVectorError("Expected the recorded DXF source")
        source_sha256 = None
        if is_dxf:
            if resolved.stat().st_size > MAX_DXF_BYTES:
                raise InspectVectorError("DXF inspection supports files up to 32 MiB")
            source_sha256 = _dxf_digest(resolved)
            if expected_dxf_digest and source_sha256 != expected_dxf_digest:
                raise InspectVectorError("DXF no longer matches the recorded SHA-256")
            if pyogrio.read_info(resolved, layer="entities").get("driver") != "DXF":
                raise InspectVectorError("input is not a GDAL-readable DXF drawing")
        layer_rows = pyogrio.list_layers(resolved)
    except InspectVectorError:
        raise
    except Exception as exc:
        raise InspectVectorError(f"could not inspect dataset: {exc}") from exc

    layers: list[VectorLayerInfo] = []
    spatial_preview = None
    cad_layer_counts = None
    cad_layer_count = None
    for layer_name, _declared_geometry in layer_rows:
        try:
            frame = gpd.read_file(resolved, layer=str(layer_name), engine="pyogrio",
                                  rows=MAX_DXF_FEATURES + 1 if is_dxf else None)
        except Exception as exc:
            raise InspectVectorError(
                f"could not read layer {layer_name!r}: {exc}"
            ) from exc

        fields = [
            FieldInfo(name=name, type=str(dtype))
            for name, dtype in frame.drop(columns=frame.geometry.name).dtypes.items()
        ]
        if is_dxf:
            if len(frame) > MAX_DXF_FEATURES:
                raise InspectVectorError(f"DXF inspection supports up to {MAX_DXF_FEATURES:,} decoded features")
            counts = frame["Layer"].value_counts()
            cad_layer_count = len(counts)
            cad_layer_counts = {
                str(name): int(count)
                for name, count in counts.head(50).items()
                if len(str(name).encode("utf-8")) <= 96 and str(name).isprintable()
            }
        elif spatial_preview is None:
            from geoagent_harness.data.spatial.skills.inspect_vector.preview import geometry_preview
            spatial_preview = geometry_preview(frame, layer_name)
        layers.append(
            VectorLayerInfo(
                name=str(layer_name),
                crs=None if is_dxf else _crs_text(frame),
                geometry_type=_geometry_type(frame),
                feature_count=len(frame),
                fields=fields,
                extent=_extent(frame),
            )
        )

    if not layers:
        raise InspectVectorError("dataset contains no vector layers")
    if source_sha256 and _dxf_digest(resolved) != source_sha256:
        raise InspectVectorError("DXF changed during inspection")

    try:
        dataset_info = pyogrio.read_info(resolved, layer=str(layer_rows[0][0]))
    except Exception as exc:
        raise InspectVectorError(f"could not read dataset metadata: {exc}") from exc

    try:
        source = resolved.relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        source = resolved.relative_to(root).as_posix()

    recommendation = _survey_crs(source_sha256, layers[0].extent) if source_sha256 else None
    return InspectVectorResult(
        source=source,
        driver=str(dataset_info.get("driver") or "Unknown"),
        layers=layers,
        spatial_preview=spatial_preview,
        cad_layer_counts=cad_layer_counts,
        cad_layer_count=cad_layer_count,
        source_sha256=source_sha256,
        cad_crs_recommendation=recommendation,
        cad_map_preview=survey_map_preview(frame, layers[0].extent) if recommendation and layers[0].extent else None,
    )
