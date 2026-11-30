"""Existing redacted, byte-bounded outcome projection shared by transports."""
import json
from geoagent_harness.contracts.redaction import redact_value

MAX_INTERFACE_OUTCOME_BYTES = 16_384


def is_completed_csv_outcome(value: object) -> bool:
    if not isinstance(value, dict) or not isinstance(value.get('discovery'), dict):
        return False
    discovery = value['discovery']
    return discovery.get('schema_version') == 'csv-discovery-v1' and discovery.get('phase') == 'completed'


def _bounded_outcome(value: object) -> object:
    """Return a redacted bounded result projection for interface inspection."""

    projected = redact_value(value)
    encoded = json.dumps(projected, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    limit = 128000 if isinstance(projected, dict) and isinstance(projected.get('table_analysis'), dict) else MAX_INTERFACE_OUTCOME_BYTES
    if is_completed_csv_outcome(projected):
        limit = 128_000  # Preserve bounded field guidance and profiling for wide tables.
    if isinstance(projected, dict) and isinstance(projected.get('region_coverage'), list):
        limit = 65_536  # All 100 bounded coverage rows must survive the report projection.
    if isinstance(projected, dict) and projected.get('turf_version') == '7.4.0':
        limit = 128_000  # The worker bounds the result to 120 KB before transport.
    if isinstance(projected, dict) and isinstance(projected.get('region_lengths'), list):
        limit = 256_000  # Bounded display paths alongside all district totals.
    if len(encoded) > limit:
        return {
            "outcome_available": True,
            "projection_truncated": True,
            "message": "Outcome is too large for the interface projection; inspect durable evidence.",
        }
    return projected

