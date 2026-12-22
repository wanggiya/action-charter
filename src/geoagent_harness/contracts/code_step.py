"""Review-only contract for bounded Python proposals."""
from hashlib import sha256
import json
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_serializer, model_validator

from geoagent_harness.contracts.paths import relative_path

Digest = Annotated[str, Field(pattern=r'^[a-f0-9]{64}$')]
MAX_CODE_BYTES = 64 * 1024
CODE_IMAGE_PATTERN = r'^(?:actioncharter-code-worker@)?sha256:[a-f0-9]{64}$'


class CodeInput(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    path: str = Field(max_length=1024)
    sha256: Digest

    @field_validator('path')
    @classmethod
    def normalize_path(cls, value):
        return relative_path(value, 'input')


class CodeArtifactInput(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    source_step: str = Field(pattern=r'^step_[1-9][0-9]*$')
    name: str = Field(pattern=r'^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,119}\.csv$')
    sha256: Digest | None = None


class OutputColumn(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    name: str = Field(min_length=1, max_length=120)
    type: Literal['string', 'integer', 'number', 'boolean']
    nullable: bool = Field(strict=True)


class TabularOutputContract(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    name: str = Field(pattern=r'^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,119}\.csv$')
    contract: Literal['tabular']
    columns: tuple[OutputColumn, ...] = Field(min_length=1, max_length=64)
    min_rows: int = Field(ge=0, strict=True)
    max_rows: int = Field(ge=0, strict=True)
    max_bytes: int = Field(gt=0, le=256 * 1024**2, strict=True)

    @model_validator(mode='after')
    def validate_bounds(self):
        if self.min_rows > self.max_rows:
            raise ValueError('Inverted output row bounds')
        if len({item.name for item in self.columns}) != len(self.columns):
            raise ValueError('Duplicate output columns')
        return self


class CodeLimits(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    cpu_seconds: int = Field(gt=0, le=120, strict=True)
    memory_mb: int = Field(gt=0, le=1024, strict=True)
    scratch_mb: int = Field(gt=0, le=256, strict=True)
    wall_seconds: int = Field(gt=0, le=180, strict=True)


class CodeStep(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    schema_version: Literal['1.0'] = '1.0'
    kind: Literal['code']
    language: Literal['python']
    image: str = Field(pattern=CODE_IMAGE_PATTERN)
    code: str = Field(min_length=1, max_length=MAX_CODE_BYTES)
    code_sha256: Digest
    inputs: tuple[CodeInput, ...] = Field(max_length=64)
    artifact_inputs: tuple[CodeArtifactInput, ...] = Field(default=(), max_length=8)
    outputs: tuple[TabularOutputContract, ...] = Field(min_length=1, max_length=16)
    limits: CodeLimits

    @model_validator(mode='after')
    def validate_proposal(self):
        raw = self.code.encode('utf-8')
        if (not self.code.strip() or b'\x00' in raw or len(raw) > MAX_CODE_BYTES
                or sha256(raw).hexdigest() != self.code_sha256):
            raise ValueError('Code does not match the bounded UTF-8 digest')
        if len({item.path for item in self.inputs}) != len(self.inputs):
            raise ValueError('Duplicate code inputs')
        if len(self.inputs) + len(self.artifact_inputs) > 64:
            raise ValueError('Too many reviewed inputs')
        if len({(item.source_step, item.name) for item in self.artifact_inputs}) != len(self.artifact_inputs):
            raise ValueError('Duplicate artifact inputs')
        if len({item.name.casefold() for item in self.outputs}) != len(self.outputs):
            raise ValueError('Duplicate code outputs')
        if sum(item.max_bytes for item in self.outputs) > self.limits.scratch_mb * 1024**2:
            raise ValueError('Declared outputs exceed scratch quota')
        return self

    @model_serializer(mode='wrap')
    def serialize_optional_artifacts(self, handler):
        payload = handler(self)
        if not self.artifact_inputs:
            payload.pop('artifact_inputs', None)
        return payload

    def review_sha256(self):
        canonical = json.dumps(self.model_dump(mode='json'), sort_keys=True,
                               separators=(',', ':'), ensure_ascii=False)
        return sha256(canonical.encode('utf-8')).hexdigest()


class CodeRunBinding(BaseModel):
    """Immutable reservation of a human approval for a single workspace step."""
    model_config = ConfigDict(extra='forbid', frozen=True)
    approval_id: str = Field(pattern=r'^approval-[0-9]{8}t[0-9]{6}z-[a-f0-9]{8}$')
    run_id: str = Field(pattern=r'^[a-f0-9]{32}$')
    step_id: str = Field(pattern=r'^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$')
    plan_sha256: Digest
    review_sha256: Digest
    manifest_sha256: Digest
    resolved_artifact_inputs: tuple[CodeArtifactInput, ...] = Field(default=(), max_length=8)

    @model_validator(mode='after')
    def resolved_inputs_have_hashes(self):
        if any(item.sha256 is None for item in self.resolved_artifact_inputs):
            raise ValueError('Resolved artifact inputs require exact digests')
        return self

    @model_serializer(mode='wrap')
    def serialize_optional_resolution(self, handler):
        payload = handler(self)
        if not self.resolved_artifact_inputs:
            payload.pop('resolved_artifact_inputs', None)
        return payload



class CodeRejectionRecord(BaseModel):
    """Content-free failure evidence from the trusted execution service."""
    model_config = ConfigDict(extra='forbid', frozen=True)
    binding: CodeRunBinding
    image_id: str = Field(pattern=r'^sha256:[a-f0-9]{64}$')
    outcome: Literal['launch_rejected', 'worker_failed', 'invalid_output', 'cleanup_unconfirmed',
                     'publication_failed']
    cleanup_confirmed: bool = Field(strict=True)


class CodeRowCountCondition(BaseModel):
    """Run a reviewed code step when a verified upstream CSV meets a row threshold."""
    model_config = ConfigDict(extra='forbid', frozen=True)
    source_step: str = Field(pattern=r'^step_[1-9][0-9]*$')
    artifact: str = Field(pattern=r'^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,119}\.csv$')
    comparison: Literal['at_least', 'less_than']
    row_count: int = Field(ge=0, le=10_000_000, strict=True)
