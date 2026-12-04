# GIS benchmark before the demo

## Spatial analysis acceptance

The next demo candidate is a question about how observations are distributed
across polygon districts. The registered read-only **Count points by region**
operation now takes a point layer, polygon layer and unique region field.
It reports counts including empty regions and reconciles every point into
assigned, outside, boundary, ambiguous or invalid. The analytical workflow
report displays the recorded results. Inputs must share a declared CRS.

The first implementation accepts local GeoPackage and GeoJSON inputs up to
32 MiB per file, 50,000 points and 100 regions. Select a layer for multilayer
files. Only points strictly inside one region with no other touching or
covering region are assigned. These are observational counts.

The temporary fixture verified two assigned points, one point in each of the
four unassigned categories, and a zero-count region. A separate test rejects
incompatible CRS. Before presenting a broader analysis demo, run the normal
launcher on a public dataset with independently checked counts. Use a
meaningful exposure denominator for rates, and evaluate one documented
uncertainty or spatial inference method appropriate to the question. Mapping
the aggregated results and the live-model workflow remain unverified.

### Line length by region

The read-only **Measure line length by region** operation uses the same vector
input checks and workflow report. Select a line input, polygon region input,
and unique region field. GeoPackage inputs with multiple layers require the
layer names. The inputs must share a projected CRS with metre axes suitable
for the study area. The operation sums planar XY lengths for LineString and
MultiLineString components. Reported quantities use metres.

It assigns only lengths inside one region. It accounts separately for lengths
outside regions (including holes), along any region boundary, and inside
overlapping regions. Boundary length takes precedence over overlap. Coincident
lines in the input are measured separately as input observations. Invalid,
empty, wrong-type or non-simple line components stop the operation. Limits are
32 MiB per file, 10,000 line features and 100 regions.

The temporary workflow verified 29 m total, with 18 m assigned, 4 m outside,
5 m on a shared boundary and 2 m in an overlap. The report retained a
zero-length district. A separate fixture rejects geographic coordinates.
Public-data and live-model acceptance are pending.

### Polygon coverage by region

**Measure polygon coverage by region** accepts Polygon and MultiPolygon zones and
regions in a shared recognized equal-area CRS with metre axes. It unions zones
before measuring each district, preserving holes and reporting total and
covered square metres and percent covered. Regions are measured independently,
so their values must not be summed if regions overlap. It is read-only and
bounded to 32 MiB per input, 1,000 zone features and 100 regions. The report
includes zero-coverage regions. A fixture covers a hole, overlapping zones and
multipart zones. Geographic CRS and Web Mercator are rejected for this measure.

### Turf.js coverage roadmap

Use the [Turf.js 7.4.0 umbrella exports](https://github.com/Turfjs/turf/blob/v7.4.0/packages/turf/index.ts)
as a pinned capability target. User-facing analyses should have documented
equivalents with typed parameters and explicit CRS, units and boundary rules.
Record constructors, iterators, helpers and indexing utilities against their
internal equivalents when users do not need separate workflow operations.
Several Turf analyses use WGS84 GeoJSON conventions. Record intentional semantic
differences and qualify each operation on reference fixtures.

| Order | Capability family | Current slice and exit evidence |
|---|---|---|
| 1 | Measurement and predicates | Regional point counts, line length and polygon coverage implemented. Add standalone distance, area, length, bearing and spatial relationships. Check metre versus angular units, boundary cases and multipart features. |
| 2 | Geometry cleanup and overlay | Add validation and bounded repair, buffer, clip, union, intersection, difference and dissolve as composable geometry operations. Reopen written outputs and check topology, attributes and CRS. |
| 3 | Spatial joins and proximity | Add general attribute joins, nearest features, line splitting and slicing, and path operations. Test ties, overlap and unmatched rows with independently checked results. |
| 4 | Geometry generation and transformation | Add grids, hulls, tessellation, triangulation, Voronoi, sampling, centroid and shape tools, simplification and coordinate transforms. Verify deterministic outputs for fixed inputs and seeds. |
| 5 | Spatial statistics and surfaces | Add documented clustering, autocorrelation and nearest-neighbor statistics, interpolation, isobands and isolines. Benchmark against known values and disclose null models and assumptions for inference. |

The [Turf coverage matrix](TURF_COVERAGE.md) tracks the named exports and flags
grouped exports that still need expansion. For the
demo, qualify one public-data workflow through the normal launcher and record
the report and map separately from this broader library coverage target.

Owner priority recorded 2026-11-22. Status: reference inventory prepared and post-execution deadline scoring implemented. The ten-case GIS pilot has a complete local 4B scorecard. External baseline and larger spatial comparison pending.

> An LLM agent for GIS data workflows that checks its own work. Here is how it scores across models on 40 realistic spatial tasks.

Freeze new architecture, governance, memory, per-role model routing and unrelated UI work. The Planner proposes, the Executor runs validated operations, deterministic checks score outputs, and the Critic interprets evidence. Use existing provider, egress and authorization controls.

| Order | Work | Acceptance |
|---|---|---|
| 1 | Audit and freeze the existing 27 tasks, fixtures, scoring and deadlines. Prepare an API baseline plan with eligible synthetic inputs and agreed call and spending limits. Run one strong reference model after approval for paid calls. | Account for all 27 tasks and record where each stopped. Compare with matching local runs and isolate representative failures before changing prompts or deadlines. One reference run can narrow the diagnosis but cannot establish the cause on its own. |
| 2 | Preserve independently verified outputs when only Critic review times out. Record Review incomplete separately. Start with the current execution path. | Report verified correctness and verified correctness with completed review. Test verified output with a review timeout, incorrect output with completed review, and a review-required task. Preserve historical scores under their original rules. |
| 3 | Build and freeze a target of 40 GIS tasks covering CRS mismatch, reprojection, joins, buffer units, invalid geometry, raster/vector overlay and read-only PostGIS queries. Audit available operations first. Use small fixtures and disposable databases. | Each task specifies inputs, expected behavior and an independent checker with tolerances where needed. Checkers accept known-correct results and reject representative wrong results. Include clarification and refusal cases. Record unsupported cases explicitly. |
| 4 | Run the frozen GIS suite on one strong API model and two local models. Add a fourth only if it answers a specific comparison question. | Account for all 40 tasks per model under shared scoring rules. Publish settings, counts, review completion, failure stages, elapsed time and reported tokens where available. Keep the 27-task diagnostic separate. |
| 5 | Prepare a one-screen README and the write-up *How LLM agents fail at spatial analysis*. | README includes a screenshot or GIF, quick start, benchmark table and links to reproducibility materials. The write-up traces two or three observed failures from proposal to verified outcome. The demo follows the comparison and can show one successful workflow and one error the checker caught. |

The [27-task inventory and baseline run plan](GIS_BASELINE_RUN_PLAN.md) is prepared. Reference dispatch remains pending the reviewed synthetic-only path and provider approval. Use eligible synthetic inputs for API calls and keep private data local. The public finish line is a clear README, results across three or four models and a public write-up grounded in reproducible evidence.

The [spatial suite design](GIS_SUITE_DESIGN.md) records the 40-slot allocation and current runtime gaps. Local Ollama is the next real-model pilot. Vultr and external API execution are deferred.

## External agents and API models (2026-11-23)

Owner decisions 2026-11-23 ([platform direction](PLATFORM_DIRECTION.md)); these replace
"Vultr and external API execution are deferred" above.

> **Postponed 2026-12-03 (owner):** X1, X2 and the wider 40-task comparison wait until agent modes (Phase 4) are ready ([decision](../decisions/2026-12-03-postpone-external-agent-comparison.md)). Existing X2 scorers stay as they are.

| Task | Work | Acceptance |
|---|---|---|
| **X1** | Claude and/or OpenAI API models through provider profiles (OpenAI directly; Claude via the LiteLLM gateway). One vendor at a time by default to save cost | Spending cap agreed first; synthetic fixtures only (egress gate refuses others with zero upstream requests); tokens/cost recorded; no key in logs |
| **X2** | Check experiment for the first post: the ten GIS pilot tasks given to Claude Code and/or Codex in a fresh container folder; outputs scored by our existing checkers; compared with ActionCharter's pilot | Version/model/date/settings/skill/cost recorded per tool; every failure kept; labelled *external agent, synthetic fixtures* |
| **G-min** | Minimum GIS operation set (after the post unless it fits): vector reprojection (current declared gap), buffer in metres (auto metric CRS), spatial join / point-in-polygon, geometry validity check and repair, clip | Each added operation has suite tasks with checkers; before/after scores reported |
| **V1–V2** | Vultr: private-cloud vLLM model, LiteLLM gateway ([section 6](PLATFORM_DIRECTION.md#6-vultr-test-environment-owner-has-one-month-of-credit)) | Remote `onsite` profile qualified; GIS pilot and suite v1 measured on the larger model |

Post framing for 11-29: *"I checked the GIS output of AI coding agents with independent
verification"* — evidence and the verification layer, not a claim of feature parity.
