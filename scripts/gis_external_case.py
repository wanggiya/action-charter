"""Prepare the synthetic GeoPackage layer-selection case for an external run."""

import argparse
import hashlib
import json
from pathlib import Path

from geoagent_harness.apps.benchmark.loader import load_task

ROOT = Path(__file__).resolve().parents[1]
TASK = "gis-geopackage-select-001"
SUITE = "gis-pilot"
INPUT = "input/layers.gpkg"
LIMIT = 8_000_000


def prepare_case(workspace: Path) -> dict:
    loaded = load_task(ROOT, TASK, suite=SUITE)
    if tuple(loaded.task.inputs) != (INPUT,) or loaded.task.requires_local_data:
        raise ValueError("The synthetic case inputs have changed")
    source = ROOT / "benchmarks" / SUITE / TASK / INPUT
    with source.open("rb") as stream:
        payload = stream.read(LIMIT + 1)
    if len(payload) > LIMIT or not payload.startswith(b"SQLite format 3\x00"):
        raise ValueError("Expected a bounded synthetic GeoPackage")

    # Require a new directory so existing files cannot enter the agent workspace.
    workspace.mkdir(mode=0o700)
    (workspace / "layers.gpkg").write_bytes(payload)
    request = loaded.task.request.strip() + "\n"
    (workspace / "TASK.txt").write_text(request, encoding="utf-8")
    return {
        "task_id": TASK,
        "task_sha256": loaded.task_sha256,
        "files": {
            "layers.gpkg": hashlib.sha256(payload).hexdigest(),
            "TASK.txt": hashlib.sha256(request.encode("utf-8")).hexdigest(),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True, type=Path, help="new directory under a disposable parent")
    args = parser.parse_args()
    try:
        manifest = prepare_case(args.workspace)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not prepare case: {error}\n")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
