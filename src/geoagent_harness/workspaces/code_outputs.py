"""Host-side validation of bounded, untrusted code-worker output frames."""
from contextlib import contextmanager
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import io
import re
from pathlib import Path
import os
from tempfile import TemporaryFile
from typing import BinaryIO

from geoagent_harness.contracts.code_step import CodeStep, OutputColumn

MAX_TRANSFER_BYTES = 256 * 1024**2
CHUNK_BYTES = 64 * 1024
NUMERIC = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?')


class CodeOutputError(ValueError):
    pass


@dataclass(frozen=True)
class VerifiedCodeOutput:
    name: str
    sha256: str
    size_bytes: int
    row_count: int


def _valid_value(value: str, column: OutputColumn) -> bool:
    if not value:
        return column.nullable
    if column.type == 'string':
        return True
    if column.type == 'boolean':
        return value in {'true', 'false'}
    if column.type == 'integer':
        return re.fullmatch(r'[+-]?[0-9]+', value) is not None
    if not NUMERIC.fullmatch(value):
        return False
    try:
        return Decimal(value).is_finite()
    except InvalidOperation:
        return False


def _verify_table(binary, contract):
    binary.seek(0)
    stream = io.TextIOWrapper(binary, encoding='utf-8', newline='')
    count = 0
    try:
        rows = csv.reader(stream, strict=True)
        if next(rows, None) != [column.name for column in contract.columns]:
            raise CodeOutputError('CSV header does not match the declared columns')
        for count, row in enumerate(rows, 1):
            if count > contract.max_rows:
                raise CodeOutputError('CSV exceeds the declared row limit')
            if len(row) != len(contract.columns):
                raise CodeOutputError(f'CSV row {count} has the wrong number of fields')
            for index, (value, column) in enumerate(zip(row, contract.columns), 1):
                if '\x00' in value or not _valid_value(value, column):
                    raise CodeOutputError(f'CSV row {count}, column {index} violates the declared type')
        if count < contract.min_rows:
            raise CodeOutputError('CSV is below the declared row minimum')
    except (UnicodeError, csv.Error) as error:
        raise CodeOutputError('CSV is malformed or contains an oversized field') from error
    finally:
        stream.detach()
    return count


@contextmanager
def _output_spool(directory, name):
    if directory is None:
        with TemporaryFile() as spool:
            yield spool
    else:
        with (directory / name).open('x+b') as spool:
            yield spool
            os.fchmod(spool.fileno(), 0o400)
            os.fsync(spool.fileno())


def verify_code_output_stream(stream: BinaryIO, proposal: CodeStep, *, staging: Path | None = None) -> tuple[VerifiedCodeOutput, ...]:
    """Read declared-order frames of unsigned big-endian size followed by CSV bytes."""
    budget = min(proposal.limits.scratch_mb * 1024**2, MAX_TRANSFER_BYTES)
    verified = []
    for contract in proposal.outputs:
        header = stream.read(8)
        if len(header) != 8:
            raise CodeOutputError('A declared output frame is missing or truncated')
        size = int.from_bytes(header, 'big')
        if size > min(contract.max_bytes, budget):
            raise CodeOutputError('Output exceeds its declared byte limit or remaining transfer budget')
        budget -= size
        digest = sha256()
        with _output_spool(staging, contract.name) as spool:
            remaining = size
            while remaining:
                chunk = stream.read(min(remaining, CHUNK_BYTES))
                if not chunk:
                    raise CodeOutputError('Output frame is truncated')
                digest.update(chunk)
                spool.write(chunk)
                remaining -= len(chunk)
            count = _verify_table(spool, contract)
        verified.append(VerifiedCodeOutput(contract.name, digest.hexdigest(), size, count))
    if stream.read(1):
        raise CodeOutputError('Unexpected bytes after the declared outputs')
    return tuple(verified)
