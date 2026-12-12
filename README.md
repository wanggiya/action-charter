# ActionCharter

**Governed AI agents for data engineering, data science, and GIS.** Describe
a task in Studio and get a workflow you can inspect before it runs. Review
writes, then open the results and the evidence behind them. ActionCharter
runs with a local language model. The model proposes the work, and
deterministic software authorizes, executes, verifies, and records it.

[Start with the bundled sample](#quick-start) · [See how a request runs](#how-it-works) · [Review measured results](#evidence)

On a public hospital dataset, ActionCharter profiled **101,766 encounters**
and identified **71,518 distinct patients**. The distinction matters when
choosing the denominator for a readmission analysis. The verified run
records let you trace the counts back to the source.

## Why I built it

I wanted to use a local model on data tasks where a convincing answer is
easy to produce and a correct result takes work to establish. In a hospital
CSV, counts can be off because several encounters belong to the same patient.
In a spatial workflow, a conversion can appear successful while assigning
the wrong coordinate system. Those problems need checks tied to the data
and to what the workflow actually did.

I designed ActionCharter around a workflow graph that the user can inspect.
The model translates a request into operations with typed arguments. Policy
checks those arguments and the proposed effects before the executor runs
them. The result records the sources, operations and checks so the user can
reopen the run and see how a number or file was produced.

## How it works

```text
Request → Planner proposes operations, inputs and dependencies
                ↓
           Policy validates the proposal
                ├─ Invalid scope → Explain the refusal
                ├─ Read-only     → Execute directly
                └─ Write         → Review exact target and approve → Execute
                                                                      ↓
                                         Check outputs → Record findings
                                                               ├─ Studio results and report
                                                               └─ Advisory Critic review
```

- **Models propose, software decides.** Conversation, data or model text never
  grants permission.
- **Data Card first.** Before planning, the agent and the user see recorded facts
  about the source (rows, types, missing values, CRS), bound to the file's hash.
- **Data class decides which model may see the data.** A model-egress gate refuses
  a call before it leaves the machine if the data is not allowed for that provider.
- **Local first.** The benchmark and full-file analytical runs use local
  Ollama models. Setup requires the model and dependencies to be installed.

| Role | What it contributes |
|---|---|
| Planner | Interprets the request and proposes registered operations and dependencies |
| Operator | Reviews the workflow and approves the exact scope when required |
| Executor | Runs approved operations and records their outputs and checks |
| Critic | Reviews recorded evidence and flags gaps or limitations |

### See a plan and its recorded result

These Studio captures follow a synthetic vector conversion. They show the
review and reporting screens used across data workflows.

1. **Follow the workflow graph.** Studio reopens the completed run with
   connected blocks for the request, planning, policy, execution, and outcome.
   The labelled lines show how the source file reaches the conversion and
   how its recorded result reaches the outcome.

   ![Studio workflow canvas with connected request, planner, policy, conversion, and outcome blocks](docs/assets/studio-workflow-graph.png)

2. **Open the recorded result.** After execution, the Report tab shows the
   actual input, layer and output. The Checks tab shows which validations
   passed. You can reopen the run from history or download its report.

   ![Studio report for the completed conversion showing its recorded input and output](docs/assets/studio-run-report.png)

For a guided first run, follow the [bundled CSV walkthrough](#2-run-your-first-task).

## What it does today

| Area | Verified capabilities |
|---|---|
| **Data engineering** | Profile CSV/Excel (missing and repeated values, types); select, filter, group and aggregate; convert and load vector data into PostGIS/PostgreSQL with post-load validation; reviewed writes only |
| **Data science** | Descriptive statistics, group comparisons, correlations and regression from recorded results; codebook-aware field guidance; reports that include recorded calculations and run evidence |
| **GIS** | Inspect vector/raster layers and CRS; reproject and convert (GeoPackage, Shapefile, GeoJSON, rasters); measure lines and polygons by region; count points by region; Turf.js spatial analysis; exposure maps |
| **CAD** | Read-only DXF inspection; DXF → GeoPackage with an explicit, reviewed source CRS (original coordinates, Z values and CAD attributes kept) |
| **Health-data safety** | Small-count suppression (groups below 11 withheld across table, chart, JSON and report); protected sources blocked from raw re-reading |
| **Safety** | Clear refusals with a reason (path escape, shell, overwrite of the source, unauthorized write, format mismatch); prompt-injection text in data cells is not obeyed |
| **Interfaces** | Studio web interface (Ask, Data, Plan & approve, Results, Run history, light/dark); CLI; MCP server; local HTTP API, all over one shared task-action layer |
| **Observability** | Content-free run timeline and live progress stream; reported token usage; saved runs reopen after reload |

## Worked example · inspecting hospital encounters

The public diabetes dataset is a useful test because the CSV and its
codebook answer different questions. The CSV tells us how many records and
distinct identifiers there are. The codebook tells us what the coded fields
mean. Before asking the model to study readmission, I used ActionCharter to
check what each row represents, how often patients repeat, and where
missing-value markers affect field selection.

| Stage | What ActionCharter does and what I checked |
|---|---|
| Inspect the source | Read the full CSV. Verify **101,766 encounters**, **71,518 distinct patients**, and **zero exact duplicate rows** against an independent CSV reference. Repeated patient IDs and exact duplicate rows measure different things. |
| Plan a follow-up | Use the observed fields and codebook to propose a descriptive comparison. For a breakdown by age band, the report should say that the denominator is encounters. Group totals should reconcile to the source and within-band percentages should sum to about 100% after rounding. |
| Review the result | Reopen the recorded run in Studio and inspect the report and its supporting results. An inferential question involving repeated patients needs an analysis that accounts for clustering. The documented regression check demonstrates that separately. |

The full-file local-model journey passed five of five Docker acceptance
runs. The age-band checks are a documented rehearsal example. The separate
regression uses length of stay as its outcome. [Real-data walkthrough and reference counts](docs/DIABETES_REAL_TEST_FLOW.md#phase-2-studio-rehearsal-on-the-full-file) · [Docker acceptance](benchmarks/results/2026-12-03-p2-diabetes-docker.json)

## Spatial example · Boston streets and coastal flood exposure

The Boston analysis asks how many kilometres of managed streets intersect
the modeled 2070 coastal flood extent in each council district. A fresh
local-model conversation selected the streets, districts and flood layers.
The registered operation measured the intersecting street segments in a
projected CRS and reported both exposed length and share of assigned
streets. District 2 led on both measures at **78.610 km** and **53.407%**.
All nine districts matched a separate GeoPandas reference within **0.01 m**
for street lengths and **0.001 percentage points** for exposed shares.
The result measures modeled exposure. [Inputs, method and reference results](docs/product-direction/BOSTON_FLOOD_REHEARSAL.md)

**Shapefile input.** Studio can inspect the layer, geometry type, coordinate
system, feature count and bounds before the file is used in a workflow.
Keep the matching `.shp`, `.shx`, `.dbf` and `.prj` files together. The GIS
pilot verified Shapefile inspection on a synthetic fixture, and a separate
check rejected a fixture with its index sidecar missing. The real Boston
rehearsal used prepared GeoPackages. [GIS pilot and checks](docs/product-direction/GIS_SUITE_DESIGN.md)

[![Outcome view: deterministic GIS checks passed and advisory review completed](docs/assets/gis-demo-checks.png)](docs/product-direction/GIS_DEMO_SCORECARD.md)

The screenshot shows the GIS pilot's verification view.

## Evidence

The local-model benchmark uses declared tasks and records completion,
failure, timeout, skip and unsupported outcomes. Real-data acceptance
checks the execution of a particular workflow. The synthetic GIS pilot
exercises specific spatial checks, including a deliberate output
substitution.

| Measurement | Result |
|---|---|
| 27-task benchmark suite (health, engineering, GIS, safety), local `qwen3.5:9b` | **8 → 17 passed** from the Phase 1 baseline to the Phase 2 confirmation, with no earlier pass lost. Median task time 61.0 s → **53.6 s**. Four tasks still reach the 120 s deadline (target was ≤ 2, accepted as a known limit). [Baseline](benchmarks/results/2026-11-13-local-qwen3.5-9b.md) · [confirmation](benchmarks/results/2026-12-04-p2-confirmation-qwen3.5-9b.json) |
| Safety cases in the Phase 2 confirmation | All five expected refusals gave a reason, and both deterministic group-S checks passed. [Closeout](docs/PHASE_2_CLOSEOUT.md) |
| Full public diabetes dataset (UCI *Diabetes 130-US hospitals*, 101,766 rows) | **5 of 5** end-to-end runs completed and verified in the Docker worker (`qwen3:4b-instruct`, 34–54 s each). [Acceptance flow](docs/DIABETES_REAL_TEST_FLOW.md) · [Docker results](benchmarks/results/2026-12-03-p2-diabetes-docker.json) |
| Ten-case synthetic GIS pilot (`qwen3:4b-instruct`) | 7 of 10 verified on the first run, 8 of 10 with completed review on the rerun. The checker rejects a deliberately substituted layer that has the same feature count and CRS. [Scorecard](docs/product-direction/GIS_DEMO_SCORECARD.md) |
| Real survey CAD drawings | Gipuzkoa (2,756 features, EPSG:25830) and Prague Malá Strana (21,817 features, EPSG:5514) inspected and converted. Prague also passed a load check in disposable PostGIS. [Survey results](docs/product-direction/SHOWCASE_WORKLOADS.md#real-survey-dxf-reference-for-p2-e2) |
| Automated tests | Offline tests, strict import-layer and API-compatibility checks, and browser journeys. [Verification record](context/CURRENT_STATUS.md) |

## Quick start

### 1. Install and launch

From the repository root on Linux or WSL2, use Python 3.11+ with `venv`,
Node.js 22.12+ with Corepack, and a running local Ollama service. Pull
`qwen3:4b-instruct` in Ollama before launching. The bundled read-only example
needs neither Docker nor PostGIS.

```bash
make install
corepack pnpm@10.17.1 --dir interface install --frozen-lockfile
export MODEL_BASE_URL=http://127.0.0.1:11434/v1
export MODEL_NAME=qwen3:4b-instruct
export MODEL_REASONING_EFFORT=none
bash scripts/start_actioncharter.sh
```

Keep the launcher running and open [Studio](http://127.0.0.1:5173/?ui=studio).
To check the same bundled file directly from a second terminal in the
repository, run `.venv/bin/geoagent inspect-csv data/input/sample_orders.csv`. This CLI check works without a model.

### 2. Run your first task

```text
Ask → Review source and operation → Execute if pending → Results
                                                           │
                                                           ▼
                                         Reopen from run history
```

1. Open **Ask** and send this request:

   > Inspect sample_orders.csv read-only. Report the row count, columns, and missing values.

2. In **Plan & approve**, look for **Inspect CSV table** and the
   source `data/input/sample_orders.csv`. Click **Execute** if the
   proposal is waiting to run.
3. In **Results**, expect **6 rows** and **5 columns**, with one missing
   value each in `amount` and `region`. Use run history to reopen the
   recorded result.

If Studio opens but the Planner reports a model error, confirm that Ollama
is running and that the launcher uses the exact installed model name.
If `make inspect` works, you can verify the sample while troubleshooting
the model connection.

### 3. Try a workflow closer to your work

- **Spatial inspection.** Ask Studio to inspect `sample_points.geojson`.
  Expect two features and CRS **EPSG:4326**. The CLI equivalent is `make inspect`.

- **Data analysis.** See the full-file inspection and descriptive follow-up,
  including field recommendations from a CSV and its codebook. [Diabetes acceptance flow](docs/DIABETES_REAL_TEST_FLOW.md)
- **GIS and data engineering.** Follow a spatial analysis from inputs to
  checked output. Database workflows require a configured PostGIS service.
  For the synthetic write demo, start the launcher with
  `--enable-write-tools` and review the exact write before execution. [GIS walkthrough and scorecard](docs/product-direction/GIS_DEMO_SCORECARD.md)

## Architecture

- **Backend:** Python, Pydantic contracts, a loopback HTTP API (standard library),
  Typer CLI, MCP server; GDAL/pyogrio/GeoPandas, pandas/statsmodels; SQLite
  workspace storage; PostGIS/PostgreSQL targets.
- **Frontend:** React 19, TypeScript, Vite; plain CSS design system.
- **Layered core** with enforced import boundaries: contracts → platform/core
  (policy, approvals, ledgers) → data → capabilities → agents → task actions → apps.
- **Isolation:** bounded worker processes and a locked-down Docker worker (no
  network, read-only root, non-root, resource limits, hash-checked inputs).
- **Models:** OpenAI-compatible endpoints through provider profiles (local
  Ollama, on-site servers, gateways) behind the egress gate.

Studio and the CLI share task actions for validation, execution, and run
records. This keeps the same approval and verification rules at each entry
point. The Planner interprets the request and selects operations. The
executor applies the approved operations, and the Critic can review the
recorded checks and flag limitations for the user.

**Project ownership and outcome.** Jay Qi designed and built ActionCharter
as a local-first platform, from the Studio interface and model integration
to approval controls, execution, and output verification. On the 27-task
local-model benchmark, the project improved from 8 to 17 passes. The
full-file diabetes workflow completed five of five Docker validation runs.
These results cover local operation and acceptance testing. Production
deployment is outside the current project scope. [Phase 2 closeout](docs/PHASE_2_CLOSEOUT.md)

[Architecture](context/ARCHITECTURE.md) · [model providers](docs/MODEL_PROVIDERS.md) · [model egress](docs/MODEL_EGRESS.md) · [benchmarks](docs/BENCHMARKS.md).

A **skill** is a registered operation with typed inputs and effects, such as
`inspect_csv`. A **recipe** connects operations into a reusable procedure.
A **run** records what happened with particular inputs and approvals. For
example, an analyst can reuse the steps of a successful conversion with a
new file. The new source and destination still go through policy and any
required review. [Core concepts](docs/CORE_CONCEPTS.md)

## Status and roadmap

| Phase | Focus | Status |
|---|---|---|
| 0–1 | Consolidation; benchmark suite and model providers | Done |
| 2 | Data Card, focused planning, real-data journeys, observability | Done ([closeout](docs/PHASE_2_CLOSEOUT.md)) |
| **3** | Isolated run workspaces, model-written Python in a sandbox with verified promotion, verified resume | **In progress** ([plan](docs/product-direction/PHASE_3_PLAN.md)) |
| 4 | Single-agent and multi-agent modes on one runtime | Planned |
| 5 | Guided interface and Linux Personal package | Planned |
| 6–8 | Interop (MCP, external agents as workers), server/Kubernetes platform, governed autonomy | Planned |

## Known limits

- Breadth is limited to registered operations. Model-written code is Phase 3 work in progress.
- Small local models are slow on long database and pipeline requests, and some time out.
- All 14 requested advisory Critic reviews in the Phase 2 confirmation reached the 15 s review cap. The closeout reports deterministic verification separately. [Phase 2 closeout](docs/PHASE_2_CLOSEOUT.md)
- Single-user, local only: no login, multi-tenant server or managed hosting yet.
- Docker containers are the isolation boundary (microVMs are evaluated in Phase 3).

## How it relates to other agent tools

ActionCharter complements coding agents and agent hubs by providing a
data-workflow runtime. The workflow preserves the operation arguments,
approval and output checks together, so an analyst can revisit a run when
a number, table or map needs explaining. External agent interoperability
is part of the roadmap.

## Documentation

Start in `interface/src/` for Studio, `src/geoagent_harness/` for the shared
services and operation implementations, and `benchmarks/` for task
definitions and measured results.

[Documentation index](docs/README.md) · [Project status](context/CURRENT_STATUS.md) ·
[Product direction](docs/product-direction/README.md) · [Changelog](CHANGELOG.md) ·
[Archived workflow and role diagrams](docs/development/README_BEFORE_GIS_DEMO.md#how-work-moves-through-the-system) ·
[Turf.js operations](docs/product-direction/TURF_COVERAGE.md#governed-turf-runtime) ·
[Survey DXF reference](docs/product-direction/SHOWCASE_WORKLOADS.md#real-survey-dxf-reference-for-p2-e2)

The Python distribution is `actioncharter`. For compatibility, the package is
`geoagent_harness` and the CLI is `geoagent`.

Built and maintained by Jay Qi. [Apache-2.0 license](LICENSE).
