# ActionCharter milestones for Phases 2–5

Planning handoff, 2026-11-28. Phase 2 is active. Phases 3–5 are planned. The numbers below identify proposed slices within the existing phases. The phase plan and working method own implementation status and formal exit criteria. The Boston recording can proceed independently of this engineering sequence. [Working method](WORKING_METHOD.md) · [Demo tracker](GIS_DEMO_TRACKER.md)

**Where to resume after the demo.** Start with 2.1. Use one saved Boston run to inventory the evidence already available before adding instrumentation. For each slice, retain the fixture or dataset version, expected result, observed result, and link to evidence. For model runs also retain model, settings, elapsed time and reported token coverage. Keep fixture results and real-model results identifiable.

**Frontend direction.** Use Studio at `/?ui=studio` for new operator journeys and browser acceptance. Extend Planner, Graph, Results and Evidence where the work belongs. Studio and CLI should refer to the same run ID and recorded facts. The Guided experience in Phase 5 will use those same task actions. Changing the default launch URL is a separate product decision.

## Phase 2 — reliable planning and a reproducible analysis

Data Card foundations (D1), source binding (D2) and focused context and skill loading (D3/K) already have engineering evidence. Build on these implementations. The following order puts diagnosis before model tuning. [Phase 2 plan and agreed quantitative targets](PHASE_2_PLAN.md)

| Slice | Deliverable and dependency | Evidence to retain |
|---|---|---|
| 2.1 Trace one run (P2-O) | Inventory existing receipts. Expose planning, execution, verification and Critic events in Studio Evidence and CLI, then use the same events for live progress. | Replay a completed run, a timeout before dispatch, and a verified output with a Critic timeout. Both clients agree on the last completed stage and run outcome. Live progress survives reconnect. Event payloads exclude prompts and source data. |
| 2.2 Accept source reuse (P2-0/D1/D2) | Reopen a saved chat, then repeat inspection with an unchanged source, changed bytes and a different worksheet. Include normal launcher/history acceptance. | Correct source and scope appear in each Data Card. An unchanged card can be reused. Changed content or selection invalidates reuse. Reopening history preserves the recorded result. |
| 2.3 Compare planning methods and roles (D3/K/M3) | After 2.1–2.2, qualify focused skills and compare Planner/Critic profiles on fixed tasks with explicit egress and review budgets. | Paired results report correctness, calls, prompt size, elapsed time and review completion. Preserve failures. Check a disallowed provider/data combination before dispatch. |
| 2.4 Apply small-cell suppression (P2-S) | Apply one configured disclosure rule to grouped health results before display, export or model-facing summaries. | With threshold 11, test groups of 10 and 11 in the table, chart, report and export. Check totals and percentages for indirect disclosure. |
| 2.5 Complete the tabular journey (P2-H) | Using 2.2–2.4, profile CSV and workbook inputs. For diabetes encounters, report missingness, duplicates and repeated patients, then propose 3–5 answerable questions. | On the full dataset, each reported statistic identifies its population, method and evidence. The owner can trace one result from question to table to downloadable report. Retain all five acceptance attempts. |
| 2.6 Join and map county health data (P2-H2) | After 2.4–2.5, join a terms-reviewed aggregate health dataset to boundaries by FIPS. | Matched, unmatched and duplicate keys reconcile to the input counts. Compare one mapped county with its source row and verify suppression across map and export. |
| 2.7 Qualify CAD input (P2-E2) | After 2.2, start with DXF layers, blocks, units and CRS confirmation. Qualify DWG after the owner selects a converter. | Known control geometry lands in the expected area. A missing CRS prompts for input. Record converter/version and layer mapping for the DWG case. |
| 2.8 Close Phase 2 | Repeat suite v1 under comparable conditions on the baseline machine. Keep the spatial benchmark on its own scorecard. | At least 15/27 pass, every prior correctness pass is preserved, at most two timeouts, median under 60 seconds, diabetes journey succeeds in at least 4/5 runs. Safety refusals have reasons. Owner checks report readability and numerical traceability. |

**Spatial benchmark and Phase 3 entry.** *Updated 2026-12-03:* the strong-API-model comparison, the 40-task set, X1 and X2 are **postponed until agent modes (Phase 4) are ready** ([decision](../decisions/2026-12-03-postpone-external-agent-comparison.md)); Vultr is optional. Phase 3 starts when the Phase 2 closeout is merged ([closeout plan](PHASE_2_PLAN.md#closeout-plan-2026-12-03--read-first)). The text below is the earlier plan. The existing ten-case pilot is a starting point. Compare the same 27 baseline tasks with one approved strong API model, then expand the fixed spatial set toward 40 tasks across 3–4 models with common scoring. Track X1 provider qualification on synthetic inputs and X2 external-agent artifact checks separately. Record owner-selected vendor, spending cap and permitted data before remote runs. For Vultr, qualify V1 private model first, V2 gateway next, and V3 disposable k3s prototype if time and credit permit. Record any open decision at the Phase 3 handoff. [GIS benchmark plan](GIS_BENCHMARK_PLAN.md) · [Platform experiments](PLATFORM_DIRECTION.md)

## Phase 3 — isolated, recoverable run workspaces

Detailed plan with task IDs: [PHASE_3_PLAN.md](PHASE_3_PLAN.md) (2026-12-04). Start after reviewing Phase 2 closeout. Extend the existing Executor and verified-run services. The Planner proposes work and the Critic interprets evidence. Deterministic services own permissions, execution, verification and artifact promotion. [Runtime design](WORKFLOW_RUNTIME.md) · [Worker design](PLATFORM_DIRECTION.md)

| Slice | Deliverable and dependency | Evidence to retain |
|---|---|---|
| 3.1 Choose a sandbox lifecycle | Measure a fresh job sandbox against a longer-lived agent workspace where supported. Record laptop RAM, cold-start time, cleanup and host constraints. | A decision record identifies the laptop default and the Linux/KVM test path, with measurements and unsupported configurations. |
| 3.2 Isolate one run | After 3.1, mount declared inputs read-only, give each run a private process directory, and snapshot identities. | Two simultaneous fixture runs cannot read each other's scratch files. Attempts to modify an input are denied. Both input hashes match after execution. |
| 3.3 Verify and promote one generated output | Execute a bounded model-proposed calculation in the sandbox. Verify its artifact before promotion. Bind subsequent agent reads to the permitted run and artifact. | A valid artifact appears in Outcomes with provenance. A wrong artifact stays in scratch. An unrelated run cannot retrieve either artifact by guessing its ID. |
| 3.4 Interrupt and resume | After 3.2–3.3, expose live graph status, declared branches and suspension at an approval boundary. Resume from verified steps. | Interrupt after a verified step. On restart reuse it only when inputs and contracts still match. A changed input invalidates reuse, expired approval requires a new decision, and a completed write occurs once. |
| 3.5 Capture a document corpus | Use the run workspace for governed fetch and HTML/PDF extraction for policy analysis (PA3). | Reopen a captured source offline and locate a quoted passage by page or offset. Record provenance and show a refused out-of-scope fetch. |

**Phase exit:** One retained journey demonstrates isolated execution, interrupted recovery, verified promotion and scoped reads. Keep the boundary test results and resource measurements with the run.

## Phase 4 — one runtime, measured agent modes

Phase 4 includes the deferred document corpus, its benchmark group D, and
mixed registered-operation/Python resume. Build the corpus before the policy
analysis showcase, and qualify mixed resume using a verified handoff from a
registered operation to an approved Python step.


Use the Phase 3 workspace and evidence contracts for both modes. Reuse the existing role controls. Keep single-agent as the Personal default. [Agent modes and phase exits](WORKING_METHOD.md) · [Policy-analysis workload](SHOWCASE_WORKLOADS.md)

| Slice | Deliverable and dependency | Evidence to retain |
|---|---|---|
| 4.1 Establish a single-agent reference | Run one spatial task and one document task with a single model agent and the governed Executor. | Record proposed operations, model calls, artifacts, checks, latency and resource use for repeatable inputs. |
| 4.2 Qualify role handoffs | Repeat 4.1 with separate Planner and Critic responsibilities over the same runtime. Pass scoped evidence references between roles. | The Critic can identify a seeded error. An unavailable reviewer leaves execution facts intact. Both modes enforce identical permissions. |
| 4.3 Test a routing decision | Compare both modes on the same held-out tasks and budgets. Agree the correctness, latency and cost criteria before evaluating defaults. | Publish per-task paired outcomes, including inconclusive cases. Enable a multi-agent default only for workload classes with demonstrated benefit. Record the reason for each mode choice. |
| 4.4 Complete the policy-analysis showcase | Using the deferred corpus and 4.2, extract positions and citations from the approved policy corpus. Score against the owner-labelled gold set. | A reviewer can locate each quoted passage, identify unsupported claims or abstentions, and compare both modes against the same labels. Retain the per-official evidence and topic map. |

**Phase exit:** A user can run the same task in either mode and inspect comparable results. The evidence supports the selected defaults and documents their limits.

## Phase 5 — Guided and Studio interfaces and a Linux Personal package

Use the Phase 2 Studio journeys as regression cases. Status 2026-12-03: Studio (`/?ui=studio`) is pre-work, not the Phase 5 redesign — Guided mode, the default-UI decision, the final icon (round-2 proposal in `tmp/design-proposal-2026-11-25/`), design tokens across the standard UI and the unassisted-user test are all still open. Guided and Studio share task actions, project state, authorization and outcome records. [Editions and interfaces](EDITIONS_AND_INTERFACES.md) · [Personal workload scope](SHOWCASE_WORKLOADS.md)

| Slice | Deliverable and dependency | Evidence to retain |
|---|---|---|
| 5.1 Build one Guided journey | Take the accepted tabular journey through source selection, plain-language question, plan, execution and report. | A user starts in Guided, opens the same run in Studio and returns to the same report with matching inputs and evidence. |
| 5.2 Polish live work and results | Extend Studio's graph and display streamed chat/report text. Show partial text while running and the verified outcome after completion. | Test a slow run, cancellation and reconnect. Display updates cannot approve a write or dispatch an operation. The completed report matches the saved evidence. |
| 5.3 Install on clean Linux | Package the Personal edition using the existing launcher and project storage contracts. Document model setup, dependencies, startup and upgrade. | Install on a clean supported Linux host, run the first inspection, restart and reopen its outcome. Upgrade a disposable installation and verify saved runs remain readable. |
| 5.4 Accept the Personal workloads | On the installed package, run health (H), engineering (E), policy analysis (PA), one-day on-demand grid ingest (G1) and deterministic anomaly checks (G2). | Keep a report or verified artifact per workload. Use a disposable database for write acceptance. G1 produces a map and Data Card. G2 checks known events against a held-out set. |
| 5.5 Test unassisted use | After 5.1–5.4, give a new user the package, quick start and a dataset. Observe installation through report download. | The user completes the hero journey without coaching. Record where they paused, fix blockers and repeat the affected step on a clean install. |

**Phase exit:** Retain the clean-install record, unassisted journey and workload evidence. Server scheduling and unattended production operations belong to the later server phases.

## Production Platform and memory follow-through

The companion plan covers PostgreSQL/PostGIS, the Compose and Kubernetes deployments, registered unattended multi-agent workflows, and the separate milestones for scoped memory, knowledge curation and export. It maps early experiments to Phases 2–5 and production acceptance to Phases 7–8. [Platform and memory milestones](PLATFORM_AND_MEMORY_MILESTONES.md)

### Phase 2 follow-up from the demo

Focused road-length and regional exposure requests with bound sources now use the existing single Planner correction when the model returns prose alone. Studio folds long Planner replies with the full reply available on demand. The exposure regression uses a fake model and a temporary fixture. Repeat the Boston prompt from a fresh Studio chat for real-model acceptance.

For 2.1, start with the existing sources of timing evidence. Planner diagnostics record request stage and elapsed time. Durable workflow records retain run and step timing, and the Critic has its own review status. Inventory which of these can be joined for one submission and which stages lack durable timestamps before defining the live event payload.

Milestone 2.1 first implementation slice. Workflow runs show the recorded run window and per-operation duration where timestamps exist. Operation duration can include deterministic validation. Standalone Critic assessment now retains its own start and finish on success and on model failure. Studio displays that duration beside assessment status, and the existing CLI workflow-runs JSON includes the same timestamps. Older records and coordinated reviews may lack that timing. A joined Planner-to-run timeline and live events remain open.

Request diagnostics now opens the workflow timing for a submission when the recorded receipt names a run in the same chat. It shows execution and verification status beside the independent review status. Reading timing uses the workflow read action. The view uses exact recorded run IDs. A separate Execute click can have its own run record without a link to the earlier planning submission. Live events and the manual Execute correlation remain open.

Studio now displays recorded data type, file size and spatial CRS on Data Cards where available. A candidate follow-up under 2.2 is to project additional recorded characteristics such as geometry type and bounds for vectors, pixel resolution and NoData for rasters, and missingness and duplicate counts for tables. Keep source scope and unknown values explicit, and verify that opening a card performs no fresh scan.

For new records, Planner submissions that produce a changed proposal and chat-bound durable workers record the plan digest. Request diagnostics can jump from a manual execution entry to earlier same-chat submissions with the same digest. Several submissions can produce identical plans, so the view lists matches. Previous records without digests cannot be correlated this way. Live stage events remain open.

For 2.5, workflow reports now include recorded statistical field guidance when the inspection retained it. Reports distinguish ordinary profiling from a run with inferential methods. Studio links the report to recorded statistical results and opens the Planner when a result action prepares a follow-up draft. Full diabetes acceptance and small-cell suppression remain open.

### Manual worksheet selection check for 2.2

Use the local synthetic workbook `data/input/test/phase2/worksheet_reuse.xlsx`.
The Sales sheet has headers `order_id, region, amount` and three records
`S01, North, 10`, `S02, South, 30`, and `S03, North, 50`. The Depots
sheet has headers `depot_id, province, capacity, is_active` and two records
`D01, MA, 100, true` and `D02, RI, 300, false`.

Start a fresh Studio chat with Inspect on send off. Send the first prompt and
execute the reviewed plan. In the same chat, send the second prompt and execute
the new plan.

> Inspect test/phase2/worksheet_reuse.xlsx, worksheet Sales. No writes.

> Inspect test/phase2/worksheet_reuse.xlsx, worksheet Depots. No writes.

Sales should show 3 rows and 3 columns. Depots should show 2 rows and 4 columns.
Both runs have the same workbook digest. Check that Depots reports `capacity`
and that Sales reports `amount` as numerical candidates. In Workflow history,
reopen Sales and confirm its original sheet and findings are still visible.
The application reader verified both selections offline. This manual check
qualifies the Studio and Planner journey with the operator's local model.

### Small-cell suppression implementation handoff for 2.4

The owner reported one likely full diabetes rehearsal pass. The formal target
still requires five recorded attempts and review of the resulting reports.

The group-count release rule is implemented and fixture-tested. It accepts
one disjoint partition of row counts, with a minimum of 11 by default. If any
positive count is below the minimum, it withholds the partition, including
labels, counts, percentages and denominator. This conservative first policy
prevents subtraction within the released table. The withheld status can reveal
that a partition contained a small cell. The rule alone offers no protection
against comparing several releases over the same source.

For integration, bind the policy and threshold in trusted source settings
before analysis. Start with a single approved aggregate view. Its output must
exclude row previews and unprotected alternate groupings. Persist and expose
the released result through one contract consumed by Studio tables and charts,
report downloads, CLI/MCP and model-facing summaries. Record the source
identity, partition definition and policy version with the release. Define how
related releases will be controlled before permitting arbitrary filters or
overlapping breakdowns on a protected source.

Test the exact same protected result across surfaces with cells of 10 and 11.
Include a complement test with a known total, attempted alternate filtering,
and access to an older unprotected run. Existing workflow outputs are outside
this first policy implementation. Keep county and shared diabetes outputs
pending full-path acceptance.

The first release adapter is available through the operator CLI command
`protected-group-counts`. It accepts one precomputed count partition as JSON
and writes the protected result to stdout. Use `--markdown` to render the same
release as a report. It accepts group labels and counts only. Duplicate group
keys and extra fields are rejected. Synthetic command tests cover the boundary
at 10 and 11 and verify that a withheld report contains neither group labels nor
a denominator. This adapter does not run a workflow or open the underlying
table. Use synthetic inputs for this slice.

Before Studio acceptance, select a durable, operator-approved release identity
and bind it to a fixed source and partition. The protected Results route and
model context must read only that released record. Verify that raw previews,
ordinary regrouping and historical unprotected results cannot be reached
through the protected route. Broader access policy for repeated releases
remains part of P2-S.

The CLI can now record one public release per operator-attested source digest
and reopen it from workspace storage. Use `protected-group-counts PARTITION
--record-source SHA256` to record and `read-protected-group-counts SHA256`
to reopen. Both commands accept `--project-root` and `--markdown`. This stores
only the protected projection. Identical public projections are idempotent.
A conflicting second release for the same digest is refused. The CLI does
not establish that the supplied digest and external partition belong together.
Keep testing on synthetic aggregates. Trusted source binding and the Studio
and model-facing read paths are still needed before P2-S acceptance.

`record-protected-csv-counts PATH --group-by FIELD` computes one approved
partition from a bounded full CSV read. It takes the source digest from that
same verified read, checks that the groups account for every record and saves
only the protected release. The CLI requires an explicit grouping and offers
no filter in this path. A second grouping for the same digest is rejected.
The older external-aggregate command remains an operator-attested path.
Studio and model context still need protected-only access. These controls
apply within this release path and do not restrict ordinary CSV inspection.

Studio **Data → Protected group counts** now opens a saved CSV-verified release
by source digest. The endpoint reads only the public workspace record and
rejects operator-attested external aggregates. The table, chart, JSON and
Markdown report share the same public projection. A Studio browser fixture
verified withheld 10/12 and released 11/12 partitions. For manual synthetic acceptance, record
`test/phase2/small_cells_withheld.csv` and
`test/phase2/small_cells_released.csv` with
`geoagent record-protected-csv-counts PATH --group-by band`. Paste each returned
`source_sha256` into Studio. The first hides both labels, counts and the
denominator. The second shows A and B with 11 rows each and 50% shares.
The local fixtures can be recreated with a `band` header and 10 or 11 A rows
followed by 11 B rows. Ordinary CSV readers and model summaries are outside
this protected view. Phase 2 suppression acceptance remains open for those paths.

CSV release creation now binds the normalized input path and verified digest
in the same workspace transaction. The bounded inspection reader denies raw
reads of that path, including profile and regrouping actions that use this
reader. Short paths and their normalized forms use the same binding. Replacing
the file at the registered path preserves the denial, and the existing saved
release remains available by digest. A second registration at the same path
is refused pending a reviewed refresh mechanism. Existing releases need
registration under the new path-binding code for this protection.

This increment is path-based within the bounded reader. Direct file consumers,
copies under other paths, historical raw records and Planner summaries still
require coverage before calling the underlying source protected across the
application.

Planner requests that explicitly name a registered CSV, and recognized
inspection follow-ups to that source, now return the saved public release
before assembling model context. A withheld reply shows the threshold and
digest without group labels or a denominator. Released replies show up to
eight rows and point to Studio for the complete approved breakdown. This
route makes no model call and leaves the current workflow in place. Synthetic
tests replace the input bytes after registration and confirm that the reply
still comes from the saved release. Direct file consumers and historical raw
results remain outside this protection.

The bounded and direct tabular readers now deny registered CSV paths. Durable
workflow history omits runs with a recorded protected input, and their
outcome, preview, report and assessment endpoints refuse access by run ID.
Saved dataset views check the source binding before returning a cached table
or grouping. Synthetic coverage creates a raw run before registration and
then attempts to reopen it through each durable-run surface.

This covers recognized input bindings. Copied artifacts, previously downloaded
reports and raw content already embedded in analytical chat snapshots need
separate handling. County data remains pending the final suppression check.

Archived analytical snapshots and saved views are now checked against registered
input paths before they are listed, opened, or restored. If the active saved
analysis references a protected CSV, the chat returns a notice in place of its
prior analysis and transcript and requires a fresh chat to send another turn.
This leaves the stored snapshot intact. The synthetic acceptance case creates
the raw analysis first, registers its source, and then checks history, chat
readback and follow-up behavior.
