"""Verify the frozen GIS reference inventory without dispatching model requests."""
import hashlib
import json
from pathlib import Path
import tempfile

from geoagent_harness.apps.benchmark.loader import load_suite


def preflight(project: Path) -> dict:
    manifest = json.loads((project / "benchmarks/gis-reference-inputs-v1.json").read_text())
    tasks = project / "benchmarks/tasks"
    if tasks.is_symlink() or tasks.parent.is_symlink():
        raise ValueError("Benchmark source directories must not be symlinks")
    with tempfile.TemporaryDirectory(prefix="actioncharter-reference-") as directory:
        snapshot = Path(directory)
        for name, digest in manifest.items():
            relative = Path(name)
            if relative.parts[:2] != ("benchmarks", "tasks") or ".." in relative.parts:
                raise ValueError("Invalid frozen artifact path")
            source = project / relative
            if source.is_symlink() or any(
                parent.is_symlink() for parent in source.parents
                if parent.is_relative_to(project) and parent != project
            ):
                raise ValueError(f"Symlink in frozen artifact path: {name}")
            if not source.is_file():
                raise ValueError(f"Missing frozen artifact: {name}")
            with source.open("rb") as stream:
                payload = stream.read(2_000_001)
            if len(payload) > 2_000_000 or hashlib.sha256(payload).hexdigest() != digest:
                raise ValueError(f"Frozen artifact does not match: {name}")
            target = snapshot / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)

        suite = load_suite(snapshot)
        if len(suite) != 27:
            raise ValueError("Expected 27 frozen task declarations")
        counts = {"eligible": 0, "unsupported": 0, "database_excluded": 0, "local_data_excluded": 0}
        maximum_calls = 0
        for item in suite:
            task = item.task
            if task.requires_local_data:
                disposition = "local_data_excluded"
            elif task.runtime == "postgis":
                disposition = "database_excluded"
            elif task.expected.kind == "unsupported":
                disposition = "unsupported"
            else:
                if not item.available:
                    raise ValueError(f"Missing bundled inputs for {task.id}")
                disposition = "eligible"
                maximum_calls += task.limits.model_calls
            counts[disposition] += 1
        if counts != {"eligible": 21, "unsupported": 3, "database_excluded": 2, "local_data_excluded": 1} or maximum_calls != 62:
            raise ValueError(f"Unexpected frozen scope or call ceiling: {counts}, {maximum_calls}")
        return {"tasks": len(suite), "artifacts_verified": len(manifest),
                "scope": counts, "maximum_model_calls": maximum_calls,
                "external_dispatch": False}


if __name__ == "__main__":
    print(json.dumps(preflight(Path(__file__).resolve().parents[1]), indent=2))
