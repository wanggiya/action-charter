"""Shared typed schemas for the harness."""

from pydantic import BaseModel, ConfigDict, Field, model_serializer


class FieldInfo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    type: str


class Extent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    min_x: float
    min_y: float
    max_x: float
    max_y: float


class VectorLayerInfo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    crs: str | None
    geometry_type: str
    feature_count: int = Field(ge=0)
    fields: list[FieldInfo]
    extent: Extent | None


class InspectVectorResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: str
    driver: str
    layers: list[VectorLayerInfo] = Field(min_length=1)
    spatial_preview: dict | None = None
    cad_layer_counts: dict[str, int] | None = None
    cad_layer_count: int | None = Field(default=None, ge=0)
    cad_crs_recommendation: dict | None = None
    cad_map_preview: dict | None = None
    source_sha256: str | None = None

    @model_serializer(mode="wrap")
    def serialize_preview(self, handler):
        payload = handler(self)
        if self.spatial_preview is None:
            payload.pop('spatial_preview', None)
        if self.cad_layer_counts is None:
            payload.pop('cad_layer_counts', None)
            payload.pop('cad_layer_count', None)
        for key in ('cad_crs_recommendation', 'cad_map_preview', 'source_sha256'):
            if payload[key] is None:
                payload.pop(key)
        return payload

