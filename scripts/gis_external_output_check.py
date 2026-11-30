"""Score synthetic external-agent GIS artifacts or inspection claims without creating a workflow receipt."""
import argparse
import json
from pathlib import Path
import tempfile

from geoagent_harness.apps.benchmark.checks import match_scalar_check, score
from geoagent_harness.apps.benchmark.loader import _safe_file, load_task
from geoagent_harness.contracts.benchmark import DeterministicExpected


ROOT = Path(__file__).resolve().parents[1]


ARTIFACT_CHECKS = {"vector_points", "raster_grid"}
ARTIFACT_LIMIT_BYTES = 8_000_000
SCALAR_CHECKS = {"row_count", "value_close", "text_equals"}


def _independent_artifact(check, workspace):
    source = _safe_file(workspace, check.path)
    if check.type == "vector_points" and any(
        Path(str(source) + suffix).exists() or Path(str(source) + suffix).is_symlink()
        for suffix in ("-wal", "-shm", "-journal")
    ):
        raise ValueError("Expected a closed GeoPackage")
    with source.open("rb") as stream:
        artifact = stream.read(ARTIFACT_LIMIT_BYTES + 1)
    if len(artifact) > ARTIFACT_LIMIT_BYTES:
        raise ValueError("Artifact exceeds checker budget")
    magic = artifact[:16]
    if check.type == "vector_points":
        if magic != b"SQLite format 3\x00":
            raise ValueError("Expected a GeoPackage container")
    elif magic[:4] not in (b"II*\x00", b"MM\x00*", b"II+\x00", b"MM\x00+"):
        raise ValueError("Expected a TIFF container")
    with tempfile.TemporaryDirectory(prefix="gis-artifact-check-") as directory:
        root = Path(directory)
        target = root / check.path
        target.parent.mkdir(parents=True)
        # Stage only the main file. External sidecars are outside this protocol.
        target.write_bytes(artifact)
        expected = DeterministicExpected(kind="deterministic", checks=(check,))
        return score(expected, {}, root)[0].model_dump(mode="json")


def _inspection_claims(workspace):
    path = _safe_file(workspace, "inspection.json")
    with path.open("rb") as stream:
        raw = stream.read(16_385)
    if len(raw) > 16_384:
        raise ValueError("Inspection claims exceed the size limit")
    document = json.loads(raw)
    if not isinstance(document, dict) or set(document) != {"claims"} or not isinstance(document["claims"], dict):
        raise ValueError("Expected an object containing a claims map")
    return document["claims"]


def check_output(task_id: str, workspace: Path) -> dict:
    loaded = load_task(ROOT, task_id, suite="gis-pilot")
    expected = loaded.task.expected
    if not isinstance(expected, DeterministicExpected):
        return {"task_id": task_id, "task_sha256": loaded.task_sha256,
                "status": "unscored", "reason": "no_deterministic_artifact_check", "checks": []}

    inspection = loaded.task.write_mode == "read_only"
    claims = None
    if inspection:
        try:
            claims = _inspection_claims(workspace)
        except (OSError, ValueError):
            pass

    rows = []
    for index, check in enumerate(expected.checks):
        row = {"status": "unscored", "reason_code": "requires_other_evidence"}
        if check.type in ARTIFACT_CHECKS:
            try:
                row = _independent_artifact(check, workspace)
            except (OSError, ValueError):
                row = {"status": "error", "reason_code": "artifact_unavailable_or_unsafe"}
        elif inspection and claims is not None and check.type in SCALAR_CHECKS and not check.field.startswith(("@", "step_")):
            try:
                passed = match_scalar_check(check, claims[check.field])
                row = {"status": "passed" if passed else "failed",
                       "reason_code": "matches" if passed else "mismatch"}
            except (KeyError, ValueError, OverflowError):
                row = {"status": "error", "reason_code": "claim_missing_or_invalid"}
        elif inspection and claims is not None and check.type == "no_file_outputs":
            scope = DeterministicExpected(kind="deterministic", checks=(check,))
            row = score(scope, {}, workspace)[0].model_dump(mode="json")
        rows.append({**row, "check_index": index})

    scored = [row for row in rows if row["status"] != "unscored"]
    if not scored:
        status = "unscored"
    elif inspection:
        status = ("inspection_claims_match" if all(row["status"] == "passed" for row in rows)
                  else "inspection_claims_not_verified")
    else:
        status = ("artifact_verified" if all(row["status"] == "passed" for row in scored)
                  else "artifact_not_verified")
    return {"task_id": task_id, "task_sha256": loaded.task_sha256,
            "status": status, "scope": "inspection_claims" if inspection else "artifact_checks_only",
            "checks": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", required=True)
    parser.add_argument("--workspace", required=True, type=Path)
    args = parser.parse_args()
    if not args.workspace.is_dir() or args.workspace.is_symlink():
        parser.error("Supply a disposable workspace containing the synthetic output")
    result = check_output(args.task, args.workspace.resolve())
    print(json.dumps(result, indent=2))
    return 0 if result["status"] in {"artifact_verified", "inspection_claims_match"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
