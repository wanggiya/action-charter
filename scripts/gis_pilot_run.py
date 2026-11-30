"""Run the GIS pilot in a disposable project and export its sanitized report."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

import httpx


ROOT = Path(__file__).resolve().parents[1]
OLLAMA = "http://127.0.0.1:11434"


def run_with_progress(command, project, env):
    """Keep stdout machine-readable while the benchmark runs."""
    started = time.monotonic()
    print("GIS pilot started. Results will be exported after the selected tasks finish.",
          file=sys.stderr, flush=True)
    with subprocess.Popen(command, cwd=project, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True) as process:
        while True:
            try:
                stdout, stderr = process.communicate(timeout=10)
                return subprocess.CompletedProcess(command, process.returncode, stdout, stderr)
            except subprocess.TimeoutExpired:
                roots = list((project / "state/benchmark-runs").glob("*/tasks"))
                active = []
                completed = 0
                for root in roots:
                    for task in root.iterdir():
                        if not task.is_dir():
                            continue
                        if (root.parent / f"{task.name}.json").is_file():
                            completed += 1
                        else:
                            active.append(task.name)
                elapsed = int(time.monotonic() - started)
                detail = f" Current task: {', '.join(sorted(active))}." if active else ""
                print(f"GIS pilot: {elapsed}s elapsed. {completed} tasks recorded.{detail}",
                      file=sys.stderr, flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--fixture", action="store_true")
    mode.add_argument("--model", help="Exact installed local Ollama model tag")
    parser.add_argument("--suite", choices=("gis-pilot", "gis-reprojection"), default="gis-pilot")
    parser.add_argument("--task", help="Run one task from the selected GIS suite")
    parser.add_argument("--output", required=True, type=Path, help="New JSON report path")
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink():
        parser.error("Choose a new report path")
    if not args.output.parent.is_dir():
        parser.error("The report parent directory must exist")
    for tool in ("ogrinfo", "ogr2ogr", "gdalinfo"):
        if not shutil.which(tool):
            parser.error(f"Missing GIS command: {tool}")

    model_identity = None
    if args.model:
        try:
            with httpx.Client(timeout=4, trust_env=False, follow_redirects=False) as client:
                response = client.get(f"{OLLAMA}/api/tags")
                response.raise_for_status()
                installed = response.json()["models"]
            model_identity = next(item for item in installed if item["name"] == args.model)
        except (httpx.HTTPError, KeyError, TypeError, ValueError, StopIteration):
            parser.error("Local Ollama must be reachable on port 11434 with the exact model installed")
        model_identity = {"name": model_identity["name"], "digest": model_identity.get("digest")}

    env = {key: os.environ[key] for key in ("PATH", "LANG", "LC_ALL", "LD_LIBRARY_PATH")
           if key in os.environ}
    env.update(PYTHONPATH=str(ROOT / "src"), MODEL_BASE_URL=f"{OLLAMA}/v1",
               MODEL_TIMEOUT_SECONDS="120", MODEL_MAX_TOKENS="1024",
               MODEL_REASONING_EFFORT="none", MODEL_RESPONSE_FORMAT="json_schema")
    if args.model:
        env["MODEL_NAME"] = args.model

    with tempfile.TemporaryDirectory(prefix="actioncharter-gis-pilot-") as directory:
        project = Path(directory)
        shutil.copytree(ROOT / "benchmarks" / args.suite, project / "benchmarks" / args.suite)
        (project / "actioncharter.workspace.json").write_text(json.dumps({
            "version": 1, "state_root": str(project / "state"),
        }))
        cli = [sys.executable, "-m", "geoagent_harness.apps.cli.main", "benchmark"]
        command = [*cli, "run", "--suite", args.suite, "--allow-fixture-writes",
                   "--project-root", str(project)]
        if args.fixture:
            command.append("--fixture")
        if args.task:
            command.extend(("--task", args.task))
        run = run_with_progress(command, project, env)
        if run.returncode not in (0, 1) or not run.stdout:
            sys.stderr.write(run.stderr)
            return 2
        summary = json.loads(run.stdout)
        exported = subprocess.run(
            [*cli, "report", summary["run_id"], "--format", "json", "--project-root", str(project)],
            cwd=project, env=env, capture_output=True, text=True, check=True,
        )
        report = json.loads(exported.stdout)
        with args.output.open("x") as stream:
            json.dump({"ollama_model": model_identity, "report": report}, stream, indent=2)
            stream.write("\n")
        print(json.dumps({"evidence_kind": report["evidence_kind"], "counts": report["counts"],
                          "verified_outputs": report["verified_correctness"],
                          "verified_with_review": report["verified_with_completed_review"]}))
        return run.returncode


if __name__ == "__main__":
    raise SystemExit(main())
