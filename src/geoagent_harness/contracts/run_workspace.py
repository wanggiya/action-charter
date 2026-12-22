"""Neutral run workspace and input lineage contracts."""
from hashlib import sha256
import json
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

from geoagent_harness.contracts.paths import relative_path

RunId = Annotated[str, Field(pattern=r'^[a-f0-9]{32}$')]
StepId = Annotated[str, Field(pattern=r'^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$')]
Digest = Annotated[str, Field(pattern=r'^[a-f0-9]{64}$')]
MAX_INPUTS = 64


class InputSnapshot(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    source_path: Annotated[str, Field(max_length=1024)]
    sha256: Digest
    size_bytes: Annotated[int, Field(ge=0, strict=True)]

    @model_validator(mode='after')
    def validate_source_path(self):
        if relative_path(self.source_path, 'input') != self.source_path:
            raise ValueError('Input snapshot requires a normalized project path')
        return self

    @property
    def filename(self) -> str:
        return sha256(self.source_path.encode()).hexdigest()


class RunEvent(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    sequence: Annotated[int, Field(ge=0, strict=True)]
    event: Literal['created', 'input_snapshotted']
    at: AwareDatetime
    previous_sha256: Digest | None
    snapshot: InputSnapshot | None
    input_count: Annotated[int, Field(ge=0, le=MAX_INPUTS, strict=True)] | None
    sha256: Digest

    @classmethod
    def build(cls, run_id, *, sequence, event, at, previous_sha256=None, snapshot=None, input_count=None):
        record = cls(sequence=sequence, event=event, at=at, previous_sha256=previous_sha256,
                     snapshot=snapshot, input_count=input_count, sha256='0' * 64)
        return record.model_copy(update={'sha256': record.digest(run_id)})

    def digest(self, run_id: str) -> str:
        payload = {'run_id': run_id, **self.model_dump(mode='json', exclude={'sha256'})}
        return sha256(json.dumps(payload, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


class RunManifest(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    schema_version: Literal['1.0'] = '1.0'
    run_id: RunId
    events: Annotated[tuple[RunEvent, ...], Field(min_length=1, max_length=MAX_INPUTS + 1)]

    @model_validator(mode='after')
    def verify_chain(self):
        previous = None
        paths = set()
        for ordinal, record in enumerate(self.events):
            expected_event = 'created' if ordinal == 0 else 'input_snapshotted'
            expected_count = len(self.events) - 1 if ordinal == 0 else None
            if (record.sequence != ordinal or record.event != expected_event or record.input_count != expected_count
                    or (record.snapshot is None) != (ordinal == 0)
                    or record.previous_sha256 != previous or record.sha256 != record.digest(self.run_id)):
                raise ValueError('Run manifest event chain failed verification')
            if record.snapshot is not None:
                if record.snapshot.source_path in paths:
                    raise ValueError('Duplicate input snapshot')
                paths.add(record.snapshot.source_path)
            previous = record.sha256
        return self

    @property
    def input_bytes(self) -> int:
        return sum(record.snapshot.size_bytes for record in self.events if record.snapshot is not None)

class RejectedScratch(BaseModel):
    """A stopped step's process directory may be removed after this deadline."""
    model_config = ConfigDict(extra='forbid', frozen=True)
    run_id: RunId
    step_id: StepId
    rejected_at: AwareDatetime
    purge_after: AwareDatetime
    device: Annotated[int, Field(ge=0, strict=True)]
    inode: Annotated[int, Field(gt=0, strict=True)]

    @model_validator(mode='after')
    def verify_deadline(self):
        if self.purge_after <= self.rejected_at:
            raise ValueError('Scratch retention deadline must follow rejection')
        return self
