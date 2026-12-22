"""Atomic publication and scoped reads of host-verified code outputs."""
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from hashlib import sha256
import os
from pathlib import Path
import re
import stat
from tempfile import TemporaryDirectory, TemporaryFile
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from geoagent_harness.contracts.code_step import CodeArtifactInput, CodeInput, CodeRunBinding, Digest, TabularOutputContract
from geoagent_harness.contracts.run_workspace import RunId
from geoagent_harness.platform.storage.files import FileJsonRecords
from geoagent_harness.workspaces.code_outputs import CodeOutputError, _verify_table, verify_code_output_stream
from geoagent_harness.workspaces.run_workspace import _exclusive, _unprotected_publication

RECORD_LIMIT = 512 * 1024


class PublishedOutput(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    contract: TabularOutputContract
    sha256: Digest
    size_bytes: int = Field(ge=0, le=256 * 1024**2, strict=True)
    row_count: int = Field(ge=0, strict=True)


class PromotionRecord(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    binding: CodeRunBinding
    code_sha256: Digest
    image: str
    image_id: str = Field(pattern=r'^sha256:[a-f0-9]{64}$')
    inputs: tuple[CodeInput, ...] = Field(max_length=64)
    artifact_inputs: tuple[CodeArtifactInput, ...] = Field(default=(), max_length=8)
    inherited_inputs: tuple[CodeInput, ...] = Field(default=(), max_length=64)
    verifier: Literal['csv-structure-v1'] = 'csv-structure-v1'
    outputs: tuple[PublishedOutput, ...] = Field(min_length=1, max_length=16)


class ReadGrant(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    reader_run_id: RunId
    promotion_sha256: Digest
    artifact_sha256: Digest


def _outcomes(store, run_id):
    store.load(run_id)
    return store.directory / run_id / 'outcomes'


def promote_code_outputs(store, binding, proposal, image_id, stream, *, check):
    """Publish one append-only directory containing every verified output and its receipt."""
    if binding.review_sha256 != proposal.review_sha256():
        raise CodeOutputError('Promotion proposal does not match reviewed evidence')
    manifest = store.load(binding.run_id)
    if manifest.events[-1].sha256 != binding.manifest_sha256:
        raise CodeOutputError('Promotion manifest no longer matches reviewed evidence')
    snapshots = {event.snapshot.source_path: event.snapshot.sha256
                 for event in manifest.events if event.snapshot is not None}
    if any(snapshots.get(item.path) != item.sha256 for item in proposal.inputs):
        raise CodeOutputError('Promotion inputs no longer match staged evidence')
    references = binding.resolved_artifact_inputs or proposal.artifact_inputs
    lineage = {value.path: value for reference in references
               for value in verified_artifact_source(store, binding.run_id, reference).inputs}
    if len(lineage) > 64:
        raise CodeOutputError('Artifact lineage exceeds the source budget')
    outcomes = store.directory / binding.run_id / 'outcomes'
    with _exclusive(outcomes) as outcomes_fd:
        target = outcomes / binding.step_id
        if target.exists() or target.is_symlink():
            raise CodeOutputError('Step already has a published outcome')
        with TemporaryDirectory(prefix='.promotion-', dir=outcomes) as temporary:
            bundle = Path(temporary) / 'bundle'
            bundle.mkdir(mode=0o700)
            verified = verify_code_output_stream(stream, proposal, staging=bundle)
            outputs = []
            for contract, observed in zip(proposal.outputs, verified, strict=True):
                evidence = asdict(observed)
                del evidence['name']
                outputs.append(PublishedOutput(contract=contract, **evidence))
            record = PromotionRecord(binding=binding, code_sha256=proposal.code_sha256,
                                     image=proposal.image, image_id=image_id, inputs=proposal.inputs, outputs=tuple(outputs),
                                     artifact_inputs=references, inherited_inputs=tuple(lineage.values()))
            FileJsonRecords(bundle, max_bytes=RECORD_LIMIT, immutable=True).create(
                'promotion.json', record.model_dump_json()
            )
            with _exclusive(bundle) as bundle_fd:
                os.fsync(bundle_fd)
            check()
            with _unprotected_publication(store.project, [item.path for item in (*proposal.inputs, *lineage.values())]):
                bundle.rename(target)
                os.fsync(outcomes_fd)
            return record


def _record(store, owner_run_id, step_id, name):
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}', step_id):
        raise CodeOutputError('Invalid published step ID')
    bundle = _outcomes(store, owner_run_id) / step_id
    record = PromotionRecord.model_validate(
        FileJsonRecords(bundle, max_bytes=RECORD_LIMIT, immutable=True).read('promotion.json')
    )
    if record.binding.run_id != owner_run_id or record.binding.step_id != step_id:
        raise CodeOutputError('Published evidence belongs to another run or step')
    output = next((item for item in record.outputs if item.contract.name == name), None)
    if output is None:
        raise CodeOutputError('Artifact is not in the promotion record')
    with _unprotected_publication(store.project, [item.path for item in (*record.inputs, *record.inherited_inputs)]):
        return bundle, record, output


def _promotion_digest(record):
    # Preserve the digest used by grants written before lineage was added.
    omitted = {name for name in ('artifact_inputs', 'inherited_inputs') if not getattr(record, name)}
    return sha256(record.model_dump_json(exclude=omitted).encode()).hexdigest()


def _grant_file(store, owner_run_id, step_id, name, reader_run_id):
    store.load(reader_run_id)
    key = sha256(f'{owner_run_id}:{step_id}:{name}:{reader_run_id}'.encode()).hexdigest()
    return FileJsonRecords(store.directory / owner_run_id / 'read-grants',
                           max_bytes=4096, immutable=True), f'{key}.json'


def grant_artifact_read(store, owner_run_id, step_id, name, reader_run_id):
    """Persist a named-run grant. Callers must separately authenticate the owner."""
    _, record, output = _record(store, owner_run_id, step_id, name)
    grant = ReadGrant(reader_run_id=reader_run_id, promotion_sha256=_promotion_digest(record),
                      artifact_sha256=output.sha256)
    records, filename = _grant_file(store, owner_run_id, step_id, name, reader_run_id)
    records.create(filename, grant.model_dump_json())
    return grant


@contextmanager
def open_code_artifact(store, owner_run_id, step_id, name, *, reader_run_id):
    """Open a promoted artifact for an authenticated run after verifying its bytes."""
    if reader_run_id != owner_run_id:
        records, filename = _grant_file(store, owner_run_id, step_id, name, reader_run_id)
        try:
            granted = ReadGrant.model_validate(records.read(filename))
        except FileNotFoundError as error:
            raise CodeOutputError('No artifact grant for this run') from error
    bundle, record, output = _record(store, owner_run_id, step_id, name)
    if reader_run_id != owner_run_id and granted != ReadGrant(
        reader_run_id=reader_run_id, promotion_sha256=_promotion_digest(record), artifact_sha256=output.sha256,
    ):
        raise CodeOutputError('Artifact grant does not match current evidence')
    with TemporaryFile() as verified:
        with os.fdopen(os.open(bundle / output.contract.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as file:
            info = os.fstat(file.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size != output.size_bytes:
                raise CodeOutputError('Published artifact identity changed')
            digest = sha256()
            remaining = output.size_bytes
            while remaining:
                block = file.read(min(remaining, 65536))
                if not block:
                    break
                digest.update(block)
                verified.write(block)
                remaining -= len(block)
            if remaining or file.read(1) or digest.hexdigest() != output.sha256:
                raise CodeOutputError('Published artifact bytes changed')
        verified.seek(0)
        yield verified


def list_run_code_artifacts(store, run_id):
    """Return content-free promotion evidence for a selected owner run."""
    from itertools import islice

    outcomes = _outcomes(store, run_id)
    records = []
    for bundle in islice(outcomes.iterdir(), 128):
        if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}', bundle.name):
            continue
        try:
            record = PromotionRecord.model_validate(
                FileJsonRecords(bundle, max_bytes=RECORD_LIMIT, immutable=True).read('promotion.json')
            )
            if (record.binding.run_id != run_id or record.binding.step_id != bundle.name
                    or record.binding.manifest_sha256 != store.load(run_id).events[-1].sha256):
                continue
            with _unprotected_publication(store.project, [item.path for item in (*record.inputs, *record.inherited_inputs)]):
                records.extend({
                    'step_id': bundle.name, 'name': item.contract.name, 'sha256': item.sha256,
                    'size_bytes': item.size_bytes, 'row_count': item.row_count, 'verifier': record.verifier,
                    'image_id': record.image_id, 'code_sha256': record.code_sha256,
                    'approval_id': record.binding.approval_id,
                    'plan_sha256': record.binding.plan_sha256,
                    'review_sha256': record.binding.review_sha256,
                    'manifest_sha256': record.binding.manifest_sha256,
                } for item in record.outputs)
        except (FileNotFoundError, CodeOutputError):
            continue
    return records


def verify_published_code_step(store, binding, proposal, image_id):
    """Verify the entire published step against its currently reviewed scope."""
    bundle = _outcomes(store, binding.run_id) / binding.step_id
    if not bundle.exists() and not bundle.is_symlink():
        return None
    record = PromotionRecord.model_validate(
        FileJsonRecords(bundle, max_bytes=RECORD_LIMIT, immutable=True).read('promotion.json')
    )
    if (record.binding != binding or record.code_sha256 != proposal.code_sha256
            or record.image != proposal.image or record.image_id != image_id
            or record.inputs != proposal.inputs or record.artifact_inputs != (binding.resolved_artifact_inputs or proposal.artifact_inputs)
            or tuple(item.contract for item in record.outputs) != proposal.outputs):
        raise CodeOutputError('Published provenance does not match the reviewed step')
    for item in record.outputs:
        with open_code_artifact(store, binding.run_id, binding.step_id, item.contract.name,
                                reader_run_id=binding.run_id) as artifact:
            if _verify_table(artifact, item.contract) != item.row_count:
                raise CodeOutputError('Published row count does not match its receipt')
    return record



@dataclass(frozen=True)
class MountedCodeArtifact:
    reference: CodeArtifactInput
    path: Path


def _artifact_source(store, run_id, reference):
    _, record, output = _record(store, run_id, reference.source_step, reference.name)
    if (record.artifact_inputs or record.inherited_inputs
            or (reference.sha256 is not None and output.sha256 != reference.sha256)
            or record.binding.manifest_sha256 != store.load(run_id).events[-1].sha256):
        raise CodeOutputError('Upstream artifact does not match its reviewed identity')
    return record, output.sha256


def verified_artifact_source(store, run_id, reference):
    if reference.sha256 is None:
        raise CodeOutputError('Artifact input requires an approved byte digest')
    return _artifact_source(store, run_id, reference)[0]


def resolve_code_artifact_inputs(store, run_id, references):
    return tuple(reference.model_copy(update={'sha256': _artifact_source(store, run_id, reference)[1]})
                 for reference in references)


@contextmanager
def mount_verified_code_artifacts(store, run_id, references):
    """Copy only exact, same-run verified artifacts into private worker mount files."""
    if not references:
        yield ()
        return
    with TemporaryDirectory(prefix='actioncharter-code-inputs-') as temporary:
        mounted = []
        transferred = 0
        for index, reference in enumerate(references):
            verified_artifact_source(store, run_id, reference)
            path = Path(temporary) / str(index)
            with open_code_artifact(store, run_id, reference.source_step, reference.name,
                                    reader_run_id=run_id) as source, path.open('xb') as copy:
                size = source.seek(0, os.SEEK_END)
                transferred += size
                if transferred > 256 * 1024**2:
                    raise CodeOutputError('Artifact inputs exceed the transfer budget')
                source.seek(0)
                digest = sha256()
                while chunk := source.read(65536):
                    digest.update(chunk)
                    copy.write(chunk)
                if digest.hexdigest() != reference.sha256:
                    raise CodeOutputError('Mounted artifact bytes differ from the reviewed digest')
                os.fchmod(copy.fileno(), 0o444)
            mounted.append(MountedCodeArtifact(reference, path))
        yield tuple(mounted)
