# GIS demo scorecard and recording plan

ActionCharter plans and runs GIS workflows with a local model, then checks the
recorded results against explicit spatial expectations. This scorecard covers
a single-model pilot on synthetic data. It is ready to use as evidence for the
local demo while the external comparisons are being prepared.

## Original pilot

Local Ollama model `qwen3:4b-instruct`. **7 of 9 supported cases verified**, and
all seven had a completed advisory review. The suite declared ten cases,
including one unsupported at the time of the run.

| Case | Original result | Critic review |
|---|---|---|
| Inspect GeoPackage | Verified | Complete |
| Select GeoPackage layer | Task deadline | Not requested |
| Inspect raster | Verified | Complete |
| Reproject raster | Verified | Complete |
| Inspect shapefile | Verified | Complete |
| Convert vector | Verified | Complete |
| Inspect empty vector | Verified | Complete |
| Inspect vector | Verified | Complete |
| Inspect mixed geometry | No proposal | Not requested |
| Reproject vector | Declared gap | Not requested |

The run used JSON schema responses, a 1,024-token response cap and a 120-second
model timeout. The runner separately allowed up to 60 seconds for advisory
review after timely execution. The correctness score came from deterministic
checks. Critic completion is reported independently.
[Original report](../../benchmarks/results/gis-pilot-full-local-4b.json)

## Later observations

On November 30, the same ten-case pilot ran from merge `6845172` with
`qwen3:4b-instruct` and the recorded generation and review budgets. Eight
cases passed deterministic checks and completed review. Mixed-geometry
inspection passed this time. GeoPackage layer selection failed planner
schema validation before execution, and the original vector reprojection
gap remained in this suite. There were no whole-task timeouts. The run
recorded 18 model calls and 15.7 minutes across its task records.
[Remeasurement report](../../benchmarks/results/2026-11-30-main-6845172-gis-qwen3-4b.json)

| Run | Recorded outcome |
|---|---|
| Targeted layer-selection and mixed-geometry follow-ups | Mixed geometry passed on its targeted attempt. Layer selection first returned no proposal, then passed on a later source snapshot. [Follow-up report](../../benchmarks/results/gis-pilot-two-case-followup-4b.json) |
| GeoPackage demo rehearsal | Layer selection verified, including all three deterministic checks, with completed Critic review. Recorded CLI wall time was 99.1 seconds. [Rehearsal report](../../benchmarks/results/gis-demo-rehearsal-4b.json) |
| New vector reprojection case | One verified run with completed Critic review on the separate reprojection suite. [Reprojection report](../../benchmarks/results/gis-vector-reprojection-local-4b.json) |

The newly installed `qwen3.5:4b` (Ollama digest prefix `d8b0f5e9760c`) was
also tried on the layer-selection browser journey. It reached the authorization
review. The harness could not confirm the exact `survey` layer in that panel
within 15 seconds and stopped before approval or execution. This single
observation leaves the cause unresolved.

The source snapshots differ across these runs. The later observations leave the
original pilot score at 7/9. Broader dataset reliability, comparisons with
external tools, and speed differences across models remain unmeasured here.

## Recording sequence

### Acceptance with the regular launcher

Use a disposable project with a copy of the synthetic `layers.gpkg` under
`data/input` and no existing `data/output/points.gpkg`. Start it with
`bash scripts/start_actioncharter.sh --enable-write-tools` and send one request:

> Inspect layers.gpkg, then export only the survey layer to
> data/output/points.gpkg and verify the result. In the outcome, summarize the
> source and output feature counts, CRS, geometry type, extent, and counts of
> missing or invalid geometries. List the checks that ran and flag anything
> you could not verify.

Pass when the plan selects the right layer and destination without graph
edits, the user can authorize and execute, and a single outcome or exported
report shows the requested facts or explicitly marks unavailable fields.
Whole-file metadata must be clearly distinguished from survey-layer facts.
The earlier browser rehearsal verified the export and its Checks tab.
This one-request report acceptance remains pending.

The first owner run timed out during Planner generation with 26 operation
schemas. A second run reached the same deadline with two schemas and 23.9 KB
of request context. The Planner now also uses short GeoPackage-specific
instructions for this new-chat request. The regression verifies both the
schema scope and the instructions sent to the model. Mixed workflows and
requests for a separate report file retain their broader scope. Neither
timeout establishes context overflow. The one-request report still needs
live acceptance.

In the disposable browser follow-up with `qwen3:4b-instruct`, the shorter
conversion prompt verified the artifact and completed Critic review. The
longer report wording sent about 12.6 KB initially. Both Planner calls returned,
but the corrected proposal failed deterministic policy validation. No run or
output was created. The export-only result remains distinct from report
acceptance.

The Planner now binds both vector operations to the one explicitly supplied
GeoPackage when that source is verified and the request uses the focused
layer-export route. The validator rejects a substituted path even if it exists.
Unavailable-input errors identify the step and field. Outcome → Report →
Analytical now shows the selected source layer and output side by side, using
recorded conversion checks for counts, CRS, geometry, extent and quality.
Unrecorded measurements appear as unavailable. The report performs no new
inspection or model call.

The fixture-model browser run verified this report against an actual
conversion. A separate live-model replay of the longer prompt completed both
model calls but stopped before dispatch with a generic request failure. The
combined live planning, conversion and reporting acceptance is still open.

### Capture sequence

1. Open a clean demo chat with the synthetic `layers.gpkg`. Ask to convert only
   the `survey` layer to `data/output/points.gpkg` and validate the result.
2. Show the graph and inspect the operation parameters. Authorize the exact
   output in the disposable project, then execute.
3. Show the verified result and Critic review if it completes. Mark any cut
   that skips waiting time. Keep the CLI rehearsal time separate from the UI
   recording.
4. Show the checker rejecting a deliberately substituted same-count layer.
   Label this as a fixture control. The equal feature count is intentional.
   The checker also compares CRS, IDs, attributes and coordinates.
5. Close with the original scorecard and its two failure modes. If the external
   experiment remains incomplete, describe the demo as a local single-model pilot.

Two real-model browser runs verified the GeoPackage output. The first ended
with the review in progress. The second, with a 60-second review budget in
the disposable project, displayed **Reviewed** in Outcome → Checks.
A separate live capture run also verified the artifact and displayed **Reviewed**.
The [outcome still](../assets/gis-demo-checks.png) is available. Video capture
remains pending. The [dated tracker](GIS_DEMO_TRACKER.md) records the remaining work.

## Same-count control for the recording

I prepared two outputs directly from the synthetic fixture and ran each through
the same artifact checker.

| Layer used | Features | CRS | Artifact check |
|---|---:|---|---|
| Requested survey layer | 2 | EPSG:4326 | Verified |
| Deliberately substituted decoy layer | 2 | EPSG:4326 | Mismatch |

The checker returns one aggregate artifact verdict for this case. The two
workflow-receipt checks were unscored in both controls. The browser rehearsal
separately checks the workflow's recorded validation.

## Short post draft

Two GeoPackages had the same feature count and CRS. Only one contained the layer
I asked for.

I’m building ActionCharter to make that difference visible in GIS workflows. In
this demo, a local model proposes a GeoPackage layer export. The user authorizes
the exact write, and an independent check reopens the file and verifies the
features. I deliberately substitute a different layer to show what a feature
count alone would miss.

In the original synthetic pilot, 7 of 9 supported tasks verified with the local 4B
model. One hit its deadline and one returned no proposal. A tenth case was
listed as unsupported at the time. The scorecard includes those failures and
keeps later reruns visible.

## Reproduce the browser rehearsal

From the checkout, build the frontend and use the existing project Playwright
installation. The browser script checks the source layer and target in the
authorization panel, verifies there is no output before Execute, then reopens
the produced GeoPackage and checks the Outcome view.

```bash
make interface-validate
node scripts/gis_reprojection_browser_check.mjs --layer-case
ACTIONCHARTER_GIS_BROWSER_MODEL=qwen3:4b-instruct \
  node scripts/gis_reprojection_browser_check.mjs --layer-case
```

The first browser run uses a fixture model. The second uses the installed model
served by Ollama on loopback port 11434. Both use a disposable project and
ephemeral interface ports. The live-model run sets a 60-second Critic review
budget inside that disposable project.

Add `--report-request` after `--layer-case` to replay the longer one-request
wording. The browser script checks authorization, artifact correctness and
Critic status. Review the report fields separately against the acceptance
criteria above.

To save the authorization and outcome stills, set
`ACTIONCHARTER_GIS_CAPTURE_DIR` to a new directory whose parent already exists.
The script saves `01-review.png` and `02-verified-output.png`. The capture
points passed in fixture mode. Use the live-model mode for public demo stills.


## Reproduce the CLI rehearsal

With the installed model served by loopback Ollama, run from the checkout.
Use a new report path.

```bash
demo_dir=$(mktemp -d)
.venv/bin/python scripts/gis_pilot_run.py --model qwen3:4b-instruct \
  --task gis-geopackage-select-001 --output "$demo_dir/rehearsal.json"
```

Compare `report.verified_correctness` and
`report.verified_with_completed_review` separately. Retain timeouts and other
failures when recording a new observation.
