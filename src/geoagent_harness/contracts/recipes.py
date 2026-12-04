"""Typed schemas for reusable workflow recipes."""

from __future__ import annotations

from typing import Any, Literal

import re
from datetime import datetime


from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    field_validator,
    model_validator,
    model_serializer,
)

_RECIPE_APPROVAL_ID = re.compile(
    r"^recipe-approval-"
    r"[0-9]{8}t[0-9]{6}z-"
    r"[a-f0-9]{8}$"
)

_SHA256 = re.compile(
    r"^[a-f0-9]{64}$"
)

_STEP_ID = re.compile(
    r"^step_[1-9][0-9]*$"
)

class RecipeExecutionStep(BaseModel):
    """Trusted recipe step prepared for execution."""

    model_config = ConfigDict(extra="forbid")

    step_id: str = Field(
        pattern=r"^step_[1-9][0-9]*$"
    )
    skill_id: str = Field(
        pattern=r"^[a-z][a-z0-9_]*$"
    )

    depends_on: list[str] = Field(
        default_factory=list
    )
    arguments: dict[str, Any] = Field(
        default_factory=dict
    )
    output_ids: list[str] = Field(
        default_factory=list
    )


class RecipeExecutionEnvelope(BaseModel):
    """Approved recipe request that has not executed."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.0"] = "1.0"

    recipe_id: str
    recipe_sha256: str = Field(
        pattern=r"^[a-f0-9]{64}$"
    )

    approval_id: str
    approved_step_ids: list[str] = Field(
        min_length=1
    )
    topological_step_ids: list[str] = Field(
        min_length=1
    )

    steps: list[RecipeExecutionStep] = Field(
        min_length=1
    )

    tool_name: Literal[
        "run_approved_recipe"
    ] = "run_approved_recipe"

    execution_performed: Literal[False] = False
    
class InspectVectorRecipeArguments(BaseModel):
    """Allowlisted recipe arguments for vector inspection."""

    model_config = ConfigDict(extra="forbid")

    path: str = Field(min_length=1)

class TurfAnalysisArguments(BaseModel):
    """Call a named Turf.js operation with bounded JSON positional arguments."""

    model_config = ConfigDict(extra="forbid")

    operation: str = Field(pattern=r"^[A-Za-z][A-Za-z0-9]{0,63}$",
                           description="Exact Turf.js 7.4 operation name, such as distance, buffer, intersect or moranIndex")
    parameters: list[JsonValue] = Field(
        max_length=12,
        description="Positional Turf arguments. Use {'$input': 0} for the first declared JSON file or {'$step': 'step_1'} for an ancestor Turf result.",
    )
    input_paths: list[str] = Field(default_factory=list, max_length=4, description="Ordered JSON/GeoJSON inputs under data/input")
    seed: int | None = Field(default=None, ge=0, le=4294967295, strict=True, description="Required for randomized operations")


class MeasureVectorGeometryArguments(BaseModel):
    """Measure a single layer's planar line length or polygon area."""

    model_config = ConfigDict(extra="forbid")

    path: str = Field(min_length=1, max_length=960, description="Local GeoPackage or GeoJSON under data/input")
    metric: Literal["length", "area"]
    layer: str | None = Field(default=None, min_length=1, max_length=120)
    length_unit: Literal["m", "km"] = "m"

    @model_validator(mode="after")
    def check_length_unit(self):
        if self.metric == "area" and self.length_unit != "m":
            raise ValueError("Length units apply only to line measurements.")
        return self


class MeasurePolygonCoverageArguments(BaseModel):
    """Measure polygon coverage by region in a shared equal-area metre CRS."""

    model_config = ConfigDict(extra="forbid")

    path: str = Field(min_length=1, max_length=960, description="Polygon zone layer under data/input")
    right_path: str = Field(min_length=1, max_length=960, description="Polygon region layer under data/input")
    region_key: str = Field(min_length=1, max_length=120, description="Unique polygon identifier field")
    zone_layer: str | None = Field(default=None, min_length=1, max_length=120)
    region_layer: str | None = Field(default=None, min_length=1, max_length=120)


class MeasureLinesByRegionArguments(BaseModel):
    """Measure line lengths by polygon region in a shared projected metre CRS."""

    model_config = ConfigDict(extra="forbid")

    path: str = Field(min_length=1, max_length=960, description="Line layer input under data/input")
    right_path: str = Field(min_length=1, max_length=960, description="Polygon region layer input under data/input")
    region_key: str = Field(min_length=1, max_length=120, description="Unique polygon identifier field")
    line_layer: str | None = Field(default=None, min_length=1, max_length=120)
    region_layer: str | None = Field(default=None, min_length=1, max_length=120)
    mask_path: str | None = Field(default=None, min_length=1, max_length=960, description="Optional polygon mask under data/input. Measures the share of each region's lines inside the union of mask polygons.")
    mask_layer: str | None = Field(default=None, min_length=1, max_length=120)



class CountPointsByRegionArguments(BaseModel):
    """Count point observations by polygon region with an explicit identifier."""

    model_config = ConfigDict(extra="forbid")
    path: str = Field(min_length=1, max_length=960, description="Point layer under data/input, GeoPackage or GeoJSON")
    right_path: str = Field(min_length=1, max_length=960, description="Polygon layer under data/input in the same CRS as the points")
    region_key: str = Field(min_length=1, max_length=120, description="Unique polygon identifier field")
    point_layer: str | None = Field(default=None, min_length=1, max_length=120)
    region_layer: str | None = Field(default=None, min_length=1, max_length=120)


class InspectRasterRecipeArguments(BaseModel):
    """Arguments for one read-only raster inspection."""

    model_config = ConfigDict(extra="forbid")

    path: str = Field(
        min_length=1,
        max_length=2000,
    )

class InspectRasterRecipeArguments(BaseModel):
    """Arguments for one read-only raster inspection."""

    model_config = ConfigDict(extra="forbid")

    path: str = Field(
        min_length=1,
        max_length=2000,
    )


class ConvertRasterRecipeArguments(BaseModel):
    """Allowlisted raster-conversion recipe arguments."""

    model_config = ConfigDict(extra="forbid")

    path: str = Field(
        min_length=1,
        max_length=2000,
    )
    target_path: str = Field(
        min_length=1,
        max_length=2000,
    )
    target_crs: str = Field(
        min_length=1,
        max_length=200,
    )
    resampling: Literal[
        "nearest",
        "bilinear",
        "cubic",
    ] = "nearest"

class _VectorFileArguments(BaseModel):
    """Allowlisted recipe arguments for vector conversion."""

    model_config = ConfigDict(extra="forbid")

    path: str = Field(min_length=1)
    target_path: str = Field(min_length=1)

    source_layer: str | None = None
    target_layer: str | None = None


class ConvertVectorRecipeArguments(_VectorFileArguments):
    """Allowlisted recipe arguments for vector conversion."""

    source_epsg: int | None = Field(default=None, strict=True, ge=1, le=999999999)

    @model_validator(mode="after")
    def explicit_dxf_crs(self):
        if self.path.lower().endswith(".dxf"):
            if self.source_epsg is None or not self.target_path.lower().endswith(".gpkg"):
                raise ValueError("DXF conversion requires an explicit source EPSG and a GeoPackage output")
        elif self.source_epsg is not None:
            raise ValueError("Explicit source EPSG is supported for DXF to GeoPackage only")
        return self


class ReprojectVectorRecipeArguments(_VectorFileArguments):
    target_path: str = Field(min_length=1, pattern=r"(?i)\.gpkg$")
    target_epsg: int = Field(strict=True, ge=1, le=999999999)


class LoadVectorToPostGISRecipeArguments(BaseModel):
    """Allowlisted arguments for one new-table PostGIS load."""

    model_config = ConfigDict(extra="forbid")

    path: str = Field(min_length=1, max_length=2000)
    target_schema: str = Field(pattern=r"^[a-z_][a-z0-9_]*$")
    target_table: str = Field(pattern=r"^[a-z_][a-z0-9_]*$")
    source_layer: str | None = Field(default=None, max_length=200)


class ValidatePostGISLayerRecipeArguments(BaseModel):
    """Allowlisted arguments for deterministic PostGIS validation."""

    model_config = ConfigDict(extra="forbid")

    target_schema: str = Field(pattern=r"^[a-z_][a-z0-9_]*$")
    target_table: str = Field(pattern=r"^[a-z_][a-z0-9_]*$")
    expected_row_count: int | None = Field(default=None, ge=0)
    expected_srid: int | None = Field(default=None, gt=0)
    expected_geometry_type: str | None = Field(default=None, max_length=100)


class GenerateReportRecipeArguments(BaseModel):
    """Bounded report request finalized by evidence persistence."""

    model_config = ConfigDict(extra="forbid")

    task_id: str | None = Field(default=None, min_length=1, max_length=200)
    target_schema: str | None = Field(default=None, pattern=r"^[a-z_][a-z0-9_]*$")
    target_table: str | None = Field(default=None, pattern=r"^[a-z_][a-z0-9_]*$")
    validation_output_id: str | None = Field(default=None, pattern=r"^[a-z][a-z0-9_]*$")

    @model_validator(mode="after")
    def identifies_report_scope(self) -> "GenerateReportRecipeArguments":
        if self.task_id is None and (self.target_schema is None or self.target_table is None):
            raise ValueError("report arguments must identify a task or PostGIS target")
        return self


class RecipeStepExecutionResult(BaseModel):
    """Result of one hard-coded recipe step dispatch."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.0"] = "1.0"

    step_id: str
    skill_id: str

    status: Literal[
        "completed",
        "completed_pending_validation",
    ]

    output_ids: list[str]
    result: dict[str, Any]

    execution_performed: Literal[True] = True
    validation_performed: bool    

class RecipeStepRunResult(BaseModel):
    """Execution and validation result for one recipe step."""

    model_config = ConfigDict(extra="forbid")

    step_id: str
    skill_id: str

    status: Literal[
        "completed",
        "validated_success",
        "validation_failed",
    ]

    execution: RecipeStepExecutionResult
    validation_result: dict[str, Any] | None = None

    execution_performed: Literal[True] = True
    validation_performed: bool


class RecipeRunResult(BaseModel):
    """Final result of one approved recipe run."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.0"] = "1.0"

    recipe_id: str
    recipe_sha256: str = Field(
        pattern=r"^[a-f0-9]{64}$"
    )
    approval_id: str

    final_status: Literal[
        "validated_success",
        "validation_failed",
    ]

    step_results: list[RecipeStepRunResult] = Field(
        min_length=1
    )

    failed_step_id: str | None = None
    warnings: list[str] = Field(
        default_factory=list
    )

    execution_performed: Literal[True] = True
    validation_performed: bool

class RecipeApprovalRecord(BaseModel):
    """Append-only approval for one exact recipe."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.0"] = "1.0"

    approval_id: str
    recipe_sha256: str
    decision: Literal["approved", "denied"]

    step_ids: list[str] = Field(
        min_length=1
    )

    approver: str = Field(
        min_length=1,
        max_length=200,
    )
    reason: str = Field(
        min_length=1,
        max_length=2000,
    )

    human_corrections: list[str] = Field(
        default_factory=list
    )

    created_at: datetime
    expires_at: datetime | None = None

    secrets_redacted: Literal[True] = True

    @field_validator("approval_id")
    @classmethod
    def approval_id_is_valid(
        cls,
        value: str,
    ) -> str:
        if not _RECIPE_APPROVAL_ID.fullmatch(
            value
        ):
            raise ValueError(
                "recipe approval ID has an "
                "invalid format"
            )

        return value

    @field_validator("recipe_sha256")
    @classmethod
    def digest_is_valid(
        cls,
        value: str,
    ) -> str:
        if not _SHA256.fullmatch(value):
            raise ValueError(
                "recipe_sha256 must be a "
                "SHA-256 digest"
            )

        return value

    @field_validator("step_ids")
    @classmethod
    def step_ids_are_valid(
        cls,
        values: list[str],
    ) -> list[str]:
        if len(values) != len(set(values)):
            raise ValueError(
                "approval step IDs must not "
                "contain duplicates"
            )

        if not all(
            _STEP_ID.fullmatch(value)
            for value in values
        ):
            raise ValueError(
                "approval contains an invalid "
                "step ID"
            )

        return values

    @field_validator(
        "created_at",
        "expires_at",
    )
    @classmethod
    def timestamps_are_aware(
        cls,
        value: datetime | None,
    ) -> datetime | None:
        if value is None:
            return None

        if (
            value.tzinfo is None
            or value.utcoffset() is None
        ):
            raise ValueError(
                "approval timestamps must include "
                "a timezone"
            )

        return value

    @model_validator(mode="after")
    def expiration_is_valid(
        self,
    ) -> "RecipeApprovalRecord":
        if (
            self.expires_at is not None
            and self.expires_at <= self.created_at
        ):
            raise ValueError(
                "expires_at must be later than "
                "created_at"
            )

        return self


class RecipeApprovalVerification(BaseModel):
    """Deterministic recipe-approval verification."""

    model_config = ConfigDict(extra="forbid")

    approved: bool
    approval_id: str | None = None
    recipe_sha256: str

    required_step_ids: list[str] = Field(
        default_factory=list
    )
    approved_step_ids: list[str] = Field(
        default_factory=list
    )
    missing_step_ids: list[str] = Field(
        default_factory=list
    )

    reason: str
 
class RecipeApprovalMatch(BaseModel):
    """One deterministic recipe and approval pairing."""

    model_config = ConfigDict(extra="forbid")

    recipe_id: str
    recipe_sha256: str = Field(
        pattern=r"^[a-f0-9]{64}$"
    )
    recipe_filename: str

    approval_id: str
    approval_filename: str
    decision: Literal[
        "approved",
        "denied",
    ]

    approved: bool
    required_step_ids: list[str] = Field(
        default_factory=list
    )
    approved_step_ids: list[str] = Field(
        default_factory=list
    )
    missing_step_ids: list[str] = Field(
        default_factory=list
    )

    created_at: datetime
    expires_at: datetime | None = None
    reason: str


class RecipeApprovalInventory(BaseModel):
    """Read-only inventory of recipe and approval matches."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.0"] = "1.0"

    matches: list[RecipeApprovalMatch] = Field(
        default_factory=list
    )
    recipes_without_matching_approval: list[str] = Field(
        default_factory=list
    )
    approvals_without_matching_recipe: list[str] = Field(
        default_factory=list
    )

    recipe_count: int = Field(ge=0)
    approval_count: int = Field(ge=0)
    valid_match_count: int = Field(ge=0)

    inventory_performed: Literal[True] = True
    recipe_modified: Literal[False] = False
    approval_modified: Literal[False] = False
    execution_performed: Literal[False] = False  

class RecipeStep(BaseModel):
    """One non-executed step in a reusable recipe."""

    model_config = ConfigDict(extra="forbid")

    step_id: str = Field(
        pattern=r"^step_[1-9][0-9]*$"
    )
    skill_id: str = Field(
        pattern=r"^[a-z][a-z0-9_]*$"
    )

    depends_on: list[str] = Field(
        default_factory=list
    )
    arguments: dict[str, Any] = Field(
        default_factory=dict
    )
    output_ids: list[str] = Field(
        default_factory=list
    )

    # This can add a conservative gate; trusted registry gates still apply.
    additional_approval_required: bool = False

    @model_serializer(mode="wrap")
    def serialize_optional_approval(self, handler):
        payload = handler(self)
        if not self.additional_approval_required:
            payload.pop("additional_approval_required", None)
        return payload

    @field_validator("depends_on")
    @classmethod
    def dependencies_are_unique(
        cls,
        values: list[str],
    ) -> list[str]:
        if len(values) != len(set(values)):
            raise ValueError(
                "depends_on must not contain duplicates"
            )

        return values

    @field_validator("output_ids")
    @classmethod
    def outputs_are_safe_and_unique(
        cls,
        values: list[str],
    ) -> list[str]:
        if len(values) != len(set(values)):
            raise ValueError(
                "output_ids must not contain duplicates"
            )

        for value in values:
            if not value:
                raise ValueError(
                    "output IDs cannot be empty"
                )

            if not value.replace("_", "").isalnum():
                raise ValueError(
                    "output IDs must contain only "
                    "letters, numbers, and underscores"
                )

            if not value[0].isalpha():
                raise ValueError(
                    "output IDs must begin with a letter"
                )

        return values


class WorkflowRecipe(BaseModel):
    """A reusable workflow that has not executed."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.0"] = "1.0"

    recipe_id: str = Field(
        min_length=1,
        max_length=100,
        pattern=r"^[a-z0-9][a-z0-9_-]*$",
    )
    status: Literal["planned"] = "planned"

    summary: str = Field(
        min_length=1,
        max_length=2000,
    )
    original_request: str = Field(
        min_length=1,
        max_length=8000,
    )

    steps: list[RecipeStep] = Field(
        min_length=1,
        max_length=100,
    )

    execution_performed: Literal[False] = False
    validation_performed: Literal[False] = False

    @field_validator("steps")
    @classmethod
    def step_ids_are_unique(
        cls,
        steps: list[RecipeStep],
    ) -> list[RecipeStep]:
        step_ids = [
            step.step_id
            for step in steps
        ]

        if len(step_ids) != len(set(step_ids)):
            raise ValueError(
                "recipe step IDs must be unique"
            )

        return steps


class RecipeValidation(BaseModel):
    """Deterministic policy result for one recipe."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.0"] = "1.0"

    valid: Literal[True] = True
    recipe_id: str
    recipe_sha256: str = Field(
        pattern=r"^[a-f0-9]{64}$"
    )

    topological_step_ids: list[str]
    approval_required_step_ids: list[str]
    write_step_ids: list[str]
    validation_required_step_ids: list[str]

    execution_performed: Literal[False] = False
