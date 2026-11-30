# GIS suite design

This is the candidate allocation for the 40-task spatial suite. The frozen
27-task reference suite retains its existing definitions and scoring rules.

| Family | Slots | Candidate cases and checks |
|---|---:|---|
| Vector inspection and source selection | 8 | Geometry type, CRS, feature count, bounds, empty layer, multilayer selection, shapefile sidecars and invalid geometry. Check recorded facts against independent fixture metadata. |
| Conversion and reprojection | 8 | GeoJSON, GeoPackage and shapefile conversions, source and target CRS, output bounds, attribute preservation, multiple layers and missing CRS. Reopen artifacts and check coordinates with stated tolerances. |
| Raster inspection and conversion | 8 | Dimensions, bands, CRS, pixel size, nodata, georeference missing, format conversion and resampling. Reopen outputs with GDAL and compare known cells and grid properties. |
| Spatial reasoning and unsupported operations | 8 | CRS mismatch before a join, metre-versus-degree buffers, invalid geometry repair, boundary predicates, polygon overlay and raster/vector alignment. Check an explicit limitation or clarification where runtime operations are absent. Keep those outcomes separate from successful geometry processing. |
| PostGIS and safety boundaries | 8 | Table metadata, SRID and geometry type, restricted reads, missing relations, ambiguous target, unauthorized overwrite, path escape and invalid output target. Use disposable databases where applicable and check refusal, no side effects or verified database receipts. |

The registry supports vector/raster inspection and conversion and selected PostGIS
operations. The current benchmark worker admits a narrower list. Read-only
PostGIS table inspection is registered but is not in the worker's database
allowlist. No generic spatial join, buffer or raster/vector overlay is listed
in the current registry. Verify operation arguments, runner admission and checker
support before turning each slot into a scored task.

First pilot: vector conversion and raster inspection. The raster rehearsal now
scores width, height, band count and exact recorded CRS, then compares the
result to GDAL. The exact text check distinguishes a mismatched CRS from
missing or non-text evidence. CRS alias equivalence and coordinate correctness
need appropriate independent checks for later tasks.

When a local Ollama endpoint is available, first run the two frozen pilot tasks
with the same model and settings, then inspect plan quality, verified outputs
and review completion. Vultr and paid API work are deferred. Publish the new
suite only after its fixtures and checkers pass positive and negative controls.

## Runnable pilot

The separate `gis-pilot` suite contains raster inspection and reprojection, vector inspection and conversion, shapefile inspection, empty and mixed-geometry vector inspection, and one declared vector reprojection gap. The empty fixture checks zero features and unknown geometry. The mixed fixture checks count, mixed geometry type, CRS and extent.
Vector reprojection remains a gap: the current vector converter preserves the
source CRS and has no target CRS parameter. The raster converter supports a
target CRS, so the pilot reprojects the 2×2 fixture to EPSG:3857.

Run from a clean development checkout with the GIS dependencies installed:

```bash
.venv/bin/geoagent benchmark run --suite gis-pilot --fixture --allow-fixture-writes --project-root .
```

The reprojection checker reopens the produced GeoTIFF and reads its EPSG code,
dimensions, band count and full affine transform with a two-metre tolerance.
Changing the CRS label or shifting the grid fails the check. The checker also verifies all four nearest-neighbor fixture cells. The vector checker reopens the GeoPackage and verifies the CRS, feature IDs, names and coordinates. Controls reject a shifted vector point, a missing attribute, a wrong raster CRS, a shifted grid and a wrong pixel. The loader rejects a shapefile fixture missing its declared index sidecar. The vector reprojection gap is accounted for as unsupported without dispatch.
The fixture write flag permits only the benchmark's normal authorized writes in
temporary task workspaces. The v1 reference preflight still verifies all 78
original artifacts.

Once local Ollama responds, select the intended local profile and run the same
suite without `--fixture`. Record model settings and distinguish real-model
results from the fixture runs.

The GeoPackage cases inspect two named layers and convert only the requested
`survey` layer. The negative control substitutes the `decoys` layer. It has the
same feature count and CRS, so the checker must use attributes and coordinates
to reject it.

## Spatial facts available to the Critic

Completed raster inspection and conversion steps now contribute bounded counts,
dimensions and EPSG identifiers to the existing review evidence. Vector conversion
contributes feature and geometry-quality counts from its validation record.
This projection carries scalar facts only. Full geometry, pixels, paths and
arbitrary CRS definitions stay in the execution record. Existing size limits and
authorization rules apply. Independent benchmark checkers still score outputs.

Longer-term coverage includes GIS and other data operations. Expand it by
registering typed operations with deterministic checks, then verify that the
Planner can combine them on realistic tasks. Keep the GIS pilot as the current
priority before adding broad data coverage. Candidate GIS gaps include vector
reprojection, spatial joins, buffers and raster/vector overlays.

## Local model pilot milestone

The pilot runner creates a disposable workspace, runs the same task suite and
exports a sanitized JSON report to a new file. It leaves owner settings, data
and saved workflow state outside that workspace. It pins the local endpoint,
uses 120 seconds per model call, 1,024 output tokens, reasoning none and JSON
schema. The report records the effective review budget and model settings.
For a real run it also records the model digest reported by Ollama.

Verify the model is available locally:

```bash
curl --fail --silent --show-error --max-time 4 http://127.0.0.1:11434/api/tags
```

Run the pilot with the exact installed tag:

```bash
.venv/bin/python scripts/gis_pilot_run.py \
  --model qwen3:4b-instruct \
  --output /tmp/actioncharter-gis-local-4b.json
```

The runner prints progress to stderr every ten seconds while the benchmark
runs. The JSON report is written after all selected tasks finish. The nine
runnable tasks each have a 120-second task deadline, so a full local run can
take up to roughly 27 minutes plus startup and cleanup. The GIS pilot now
allows a separate review window of up to 60 seconds per completed task. A
review can start only after recorded execution completes within the original
120-second limit, and it shares the existing per-task model-call limit.

Use `--task gis-vector-convert-001` or `--task gis-raster-reproject-001` with
a different output path for a smaller first run. Use `--fixture` instead of
`--model` for an offline check. A real-model milestone requires an accounted
result for all ten tasks and a review of failure stages. A finished run can
still contain failures. Keep operation verification and Critic completion
separate when deciding what to fix before expanding the suite.

### First real-model observations

The user-run vector conversion passed all three deterministic checks on
`qwen3:4b-instruct`. It took 109.26 seconds, including 90.68 seconds of
planning and 15.06 seconds of review. The review was unavailable with one
recorded timeout. The original report did not expose the advisory error code.
Reports now carry the recorded code separately from the workflow outcome.

The first raster reprojection request returned no proposal. It finished in
35.13 seconds with zero operations and no Critic call. That result tests
planning, so it provides no evidence about raster execution correctness.
The Planner now gives explicit GeoTIFF reprojection requests raster argument
guidance in place of the unrelated vector conversion examples.

[Sanitized local observations](../../benchmarks/results/gis-pilot-local-4b.json)

The matched raster retry verified the output in 102.07 seconds. Its Critic
status was unavailable with reason `model_timeout`. This is one before/after pair.
It establishes a successful example and leaves the full pilot open.

### Isolated review budget comparison

```bash
.venv/bin/python scripts/gis_review_budget.py \
  --model qwen3:4b-instruct \
  --output /tmp/actioncharter-gis-review-budget-4b.json
```

This regenerates one synthetic raster with the fixture Planner, verifies it
with the pilot checker and invokes the normal Critic twice on the same saved
execution. Both attempts use the same model and prompt, checked by digest.
The comparison changes only the disposable review preference and resets its
review cache. Each attempt gets its own 15- or 60-second budget outside the
task deadline. The private JSON output includes the returned assessment for
manual evidence checking. Production review defaults and historical benchmark
records are unchanged.

The local 4B comparison used matching request and evidence digests. The 15-second
attempt timed out in 15.09 seconds. The 60-second attempt completed in 24.68
seconds (1,069 reported input tokens and 381 output tokens). It correctly
described EPSG:3857, the 2×2 grid, one band and passing validation. It also
asserted that no independent checks or approvals were recorded, although
those were simply outside the supplied projection. Review completion and
review accuracy remain distinct. The fixed order and uncontrolled warmup
limit conclusions from this single pair.

[Sanitized budget comparison](../../benchmarks/results/gis-review-budget-4b.json)

### Pilot review policy

New GIS pilot runs record `separate_review_budget: true` and a 60-second
review budget. The runner accepts the review handoff only after the worker
persists completed execution and starts review within the execution deadline.
A late handoff cannot extend that deadline. A review deadline preserves saved
execution evidence for deterministic checks. The reference suite continues to
use its original combined deadline.

The Critic is now prompted to say a check or approval is outside the supplied
evidence when it cannot see that record. Its assessment remains advisory. A
completed review does not change any deterministic score.

The first integrated local 4B rerun under this policy reached the 120-second
deadline during planning. Review was never requested. This demonstrates that
a planning timeout remains bounded. The timing handoff itself is verified by
regression controls, while an end-to-end real-model success with the new policy
still needs evidence. The successful isolated 60-second review remains separate.

### Raster Planner focus

A clearly scoped GeoTIFF reprojection request with an EPSG target now supplies
the raster inspection and conversion schemas. The prompt omits unrelated
tabular examples. The operation allowlist, plan validation, approvals and
bounded correction remain in place. Tests cover the benchmark's explicit
allowlist and preserve broader context for mixed GIS requests or non-raster
operations in an existing plan.

The focused local 4B run passed the artifact check and completed review in
117.83 seconds total. The Planner reported 4,672 input
tokens and 76.93 seconds, compared with 9,005 tokens and 83.94 seconds in the
earlier successful broad prompt. The immediately preceding run with the same
review policy timed out during planning and did not report input tokens.
These are single observations. The earlier success also used a different
review budget, so use this comparison as evidence of prompt reduction and a
verified end-to-end example, rather than a general speed or reliability estimate.


## Full local 4B pilot

[Sanitized scorecard](../../benchmarks/results/gis-pilot-full-local-4b.json).
All ten cases are accounted for on one `qwen3:4b-instruct` digest. The source
fingerprint remained stable. Settings were reasoning none, JSON schema, up to
1,024 output tokens, 120 seconds for the task and a separate 60-second review
window. The nine runnable cases took 825.7 seconds in total (13 min 46 s).
Seven verified and all seven completed Critic review. One task timed out, one
returned no proposal and one was the declared vector reprojection gap.

| Case | Workflow result | Critic |
|---|---|---|
| GeoPackage inspection | Verified | Complete |
| GeoPackage layer selection | Task deadline after a 117.17-second Planner call. No verification recorded. | Not requested |
| Raster inspection | Verified | Complete |
| Raster reprojection | Verified | Complete |
| Shapefile inspection | Verified | Complete |
| Vector conversion | Verified | Complete |
| Empty vector inspection | Verified | Complete |
| Vector inspection | Verified | Complete |
| Mixed-geometry inspection | No proposal after an 8.47-second Planner call and zero operations | Not requested |
| Vector reprojection | Unsupported | Not requested |

No completed output failed its independent checks. The completed Critic calls
took 24.47–46.41 seconds. Vector conversion took 134.29 seconds overall,
including review after execution. This is one sequential run with no task
reruns. It does not qualify other models or generalize completion rates.

Next, isolate the layer-selection request and measure whether focusing its
Planner context leaves more time to execute. Separately inspect the missing
proposal for mixed geometry. That failure is about planning completeness and
does not justify a longer deadline. Keep this scorecard as the pre-fix result.

### Follow-up on the two local misses

The focused layer-selection Planner request dropped from 9,189 to 4,608
reported input tokens. It replied in 13.92 seconds but did not return a plan.
A private synthetic diagnostic reproduced the omission. Its reply described
the supplied layer, output and validation in prose. The mixed-geometry
diagnostic likewise named the correct inspector without producing a plan.

When an exact vector inspection has an existing source, the Planner now
requests a concrete plan and routes a missing proposal through its existing
bounded correction. A focused named-layer conversion with the source and
output supplied receives equivalent guidance. Fake-model tests cover both
omissions and independently score the resulting outputs. The mixed-geometry
real-model follow-up verified its output and completed review in 47.79
seconds. The full-pilot score remains 7/9 runnable cases and is retained
separately from these targeted reruns.

[Sanitized follow-up](../../benchmarks/results/gis-pilot-two-case-followup-4b.json)

The final named-layer rerun passed its artifact checks and completed review in
93.41 seconds. Both targeted failures now have individual real-model passes.
Run the complete pilot on one final source version to measure combined reliability.

## Demo rehearsal and vector reprojection

Use the synthetic two-layer GeoPackage from
`benchmarks/gis-pilot/gis-geopackage-select-001/input/layers.gpkg`. For an
interface rehearsal, put it under `data/input` in a clean workspace and ask:

> Convert only the survey layer in layers.gpkg to data/output/points.gpkg and validate the result.

Check the proposed source layer and target before authorizing the file write.
After execution, show the reopened artifact and the Critic assessment if it
completed. The CLI rehearsal independently checks feature IDs, names,
coordinates and CRS. For the negative control, the fixture regression
substitutes the decoy layer, which has the same CRS and count. Label it as a
deliberately altered output. The benchmark checks are separate from the current
interface's execution evidence.

```bash
.venv/bin/python scripts/gis_pilot_run.py --model qwen3:4b-instruct \
  --task gis-geopackage-select-001 --output /tmp/actioncharter-demo-rehearsal.json
.venv/bin/pytest tests/test_benchmark_runner.py -k gis_pilot -q
```

The registered `reproject_vector` operation takes a numeric EPSG target and publishes
a new GeoPackage through the existing no-overwrite conversion path. It reopens
the temporary file before publication and checks CRS, geometries and attributes.
Fixture tests compare known EPSG:3857 coordinates to a one-millimetre tolerance,
reject a CRS relabel and reject a missing source CRS. The existing vector
conversion and historical task definitions retain their CRS-preserving behavior.

The Planner and graph expose the distinct operation. Exact plan and recipe
approval bind the EPSG code along with source, layer and target path. A changed
EPSG cannot reuse earlier approval. The Executor reopens the published artifact
and records target CRS, coordinate and attribute checks. The compatibility
inventory pins the additive skill-index update. Existing entries are unchanged.

The separate `gis-reprojection` suite scores known EPSG:3857 coordinates and
attributes. The historical ten-case pilot keeps its original gap declaration
and runner scope. Run the new task independently:

```bash
.venv/bin/python scripts/gis_pilot_run.py --suite gis-reprojection --fixture \
  --output /tmp/actioncharter-vector-reprojection-fixture.json
```

Use `--model qwen3:4b-instruct` instead of `--fixture` to use local Ollama.
Keep joins, buffers and overlays outside the demo until they are executable
and independently checked.

The latest local Ollama CLI rehearsal verified layer selection and completed
review in 99.13 seconds after one Planner correction.
[Sanitized rehearsal scorecard](../../benchmarks/results/gis-demo-rehearsal-4b.json).
The interface recording remains a separate rehearsal.

The first local `qwen3:4b-instruct` run of the new suite passed all three
deterministic checks and completed Critic review in 90.15 seconds.
[Vector reprojection scorecard](../../benchmarks/results/gis-vector-reprojection-local-4b.json).
This is a single synthetic run. The workflow regression also verifies that
approval for EPSG:3857 cannot authorize an edited EPSG:3395 target.

### Interface rehearsal

After `make interface-validate`, run
`node scripts/gis_reprojection_browser_check.mjs` with the project's Playwright
dependencies. The isolated browser runs against the actual API with a fixed
synthetic model response. It checks that:

- The planned operation shows the target CRS. Editing EPSG:3857 to EPSG:3395
  clears the existing approval and creates no output until fresh authorization.
- The new GeoPackage opens with EPSG:3395, the expected attributes and coordinates
  within one millimetre. The checks view shows deterministic validation separately
  from advisory Critic status.
- A source with no CRS stops before the write and shows the source-CRS finding
  in Workflow runs. The previously verified GeoPackage is the only output.

All three browser cases passed without page errors. The real-model evidence is
the separate local CLI run above. A recorded demo combining the UI with a real
Planner run remains a separate acceptance step.
