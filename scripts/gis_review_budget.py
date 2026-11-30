"""Compare two real Critic budgets on one verified synthetic raster execution."""
import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import time

import httpx
import yaml

from geoagent_harness.apps.benchmark.runner import run_suite
from geoagent_harness.platform.model_gateway import SharedModelClient
from geoagent_harness.platform.model_gateway.catalog import (
    ReviewTimeoutSelection, review_timeout_preference, select_review_timeout,
)
from geoagent_harness.platform.model_settings import load_model_settings
from geoagent_harness.task_actions.run_assessment import assess_run
from geoagent_harness.task_actions.workflow_runs import _directory, _read, _write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink() or not args.output.parent.is_dir():
        parser.error("Choose a new report path in an existing directory")

    endpoint = "http://127.0.0.1:11434"
    try:
        with httpx.Client(timeout=4, trust_env=False, follow_redirects=False) as client:
            response = client.get(endpoint + "/api/tags")
            response.raise_for_status()
            model = next(item for item in response.json()["models"] if item["name"] == args.model)
    except (httpx.HTTPError, KeyError, ValueError, StopIteration):
        parser.error("Start local Ollama and confirm the exact model tag is installed")
    settings = load_model_settings({
        "MODEL_NAME": args.model, "MODEL_BASE_URL": endpoint + "/v1",
        "MODEL_TIMEOUT_SECONDS": "60", "MODEL_MAX_TOKENS": "1024",
        "MODEL_REASONING_EFFORT": "none", "MODEL_RESPONSE_FORMAT": "json_schema",
    })

    task_id = "gis-raster-reproject-001"
    repo = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="actioncharter-review-budget-") as directory:
        project = Path(directory)
        fixture = project / "benchmarks/gis-pilot" / task_id
        shutil.copytree(repo / "benchmarks/gis-pilot" / task_id, fixture)
        (project / "actioncharter.workspace.json").write_text(json.dumps({
            "version": 1, "state_root": str(project / "state"),
        }))
        manifest_file = fixture / "task.yaml"
        manifest = yaml.safe_load(manifest_file.read_text())
        # One fixture Planner call, with no incidental fixture Critic call.
        manifest["limits"]["model_calls"] = 1
        manifest_file.write_text(yaml.safe_dump(manifest))
        result, run_dir = run_suite(project, suite="gis-pilot", fixture=True, allow_fixture_writes=True)
        if result["counts"]["passed"] != 1:
            raise SystemExit("Fixture execution or verification failed")
        root = run_dir / "tasks" / task_id
        observation = json.loads((root / "observation.json").read_text())
        run_id = observation["run"]["run_id"]
        artifact = root / "data/output/grid-3857.tif"
        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        records = _directory(root)
        attempts = []
        for seconds in (15, 60):
            revision = review_timeout_preference(root)["revision"]
            select_review_timeout(root, ReviewTimeoutSelection(seconds=seconds, expected_revision=revision))
            # Reset only the review cache on this disposable run. Keep its
            # identity and execution evidence identical across both attempts.
            original = _read(records, run_id, project_root=root)
            original.pop("critic_review", None)
            _write(records, original, project_root=root)
            calls = []

            class MeasuredClient:
                def complete(self, request):
                    payload = request.model_dump(mode="json", exclude={"timeout_seconds"})
                    call = {"request_sha256": hashlib.sha256(json.dumps(
                        payload, sort_keys=True, separators=(",", ":"),
                    ).encode()).hexdigest()}
                    calls.append(call)
                    answer = SharedModelClient(replace(settings, timeout_seconds=seconds)).complete(request)
                    call.update(input_tokens=answer.prompt_tokens, output_tokens=answer.completion_tokens)
                    return answer

            print(f"Reviewing verified raster with {seconds}s budget", flush=True)
            started = time.monotonic()
            reviewed = assess_run(root, run_id, model_client=MeasuredClient())
            elapsed = round(time.monotonic() - started, 3)
            review = reviewed["critic_review"]
            if len(calls) != 1 or hashlib.sha256(artifact.read_bytes()).hexdigest() != digest:
                raise SystemExit("Review reuse or changed artifact invalidated the comparison")
            attempts.append({
                "budget_seconds": seconds, "elapsed_seconds": elapsed,
                "status": review["status"], "reason_code": review.get("error_code"),
                "evidence_sha256": review["source_sha256"], **calls[0],
                "assessment": review.get("assessment"),
            })
        for key in ("request_sha256", "evidence_sha256"):
            if attempts[0][key] != attempts[1][key]:
                raise SystemExit("Review inputs differed between attempts")
        report = {"task": task_id, "model": args.model, "model_digest": model["digest"],
                  "artifact_sha256": digest, "execution": "fixture_verified",
                  "review": "real_local_model", "fixture_checks": result["results"][0]["checks"],
                  "source_sha256": result["context"]["source_sha256"],
                  "settings": {"reasoning_effort": "none", "max_tokens": 1024, "response_format": "json_schema"},
                  "attempts": attempts, "limitations": [
                      "Fixed order and uncontrolled warmup. One pair does not qualify a default.",
                      "Assessment text is from synthetic evidence and requires review before publication.",
                  ]}
        with args.output.open("x") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")


if __name__ == "__main__":
    main()
