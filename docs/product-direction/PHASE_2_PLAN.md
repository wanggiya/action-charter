# Phase 2 — Data Card and planning efficiency

2026-11-17. Owner authorized P1-X closeout and the first Data Card slice.
Phase 1 [exit evidence](../PHASE_1_CLOSEOUT.md) is recorded; Git remains owner-managed.
This plan extends the existing phase table, not the historical checkpoint series.

| ID | Scope | Depends on | Measurable acceptance | Status |
|---|---|---|---|---|
| P2-GIS | Reference baseline, Critic timeout scoring, 40-task spatial comparison and public write-up | Existing 27-task suite | Three or four models, shared spatial scoring, reproducible results and short README. [Plan](GIS_BENCHMARK_PLAN.md) | Local ten-case pilot and Boston reference recorded. Wider spatial comparison and write-up remain open. |
| P2-DEMO | Record a verified workflow and a spatial error the checker caught | Verified demo examples | Both examples trace to recorded results | First post published by owner on 2026-11-29. Further comparison material remains open. |
| P2-0 | **Fix first:** project-identity check fails after a WSL restart ("Copied project identity"): device number changed while path, inodes and project UUID are unchanged | — | Same path + same inodes + same UUID is accepted after a device-number change; a real copy is still refused; reviewed recovery, no `--initialize`/`--rebind`, no state reset; owner launcher starts | Implemented/automatically verified (#100): final3,161-test passing coverage, interface/browser/strict gates. Current owner status stable without recovery; normal launcher/history acceptance pending. |
| P2-D1 | Shared typed Data Card over existing bounded discovery/inspection evidence | P1-X | Same card contract in existing CLI/MCP results, Planner context and result Overview; missing facts explicit; bounded payload; no new scanner or authority; sample/selected-table/full-file scopes distinct | Implemented/verified (#98), merged in PR #99: all3,120 tests have passing coverage across full/completion runs; interface/browser/CLI/strict gates passed. Bounded real local-model context observations retained; no efficiency improvement claim. |
| P2-D2 | Source selection and fresh/reusable card lifecycle before planning | D1 | Changed bytes/worksheet/filter cannot silently reuse a card; explicit read policy retained; refresh never scans/calls a model; missing/ambiguous inputs ask one concrete question | Implemented/automatically verified (#101): all3,200 final-source offline tests passed in four disjoint groups; interface/browser/strict gates passed. Bounded real4B comparison retained; no speed/reliability win established. Owner manual acceptance pending. |
| P2-D3 | Focused capability context and validated recipe routing | D2 | Same fixed tasks/model/settings measured before/after; fewer bytes/calls/time only claimed with equal or better deterministic correctness; full operation policy remains | Engineering slice and inspection-scope repair implemented/automatically verified (#102): all3,224 tests in four disjoint groups plus interface/browser/strict gates. One real4B pair changed a wrong-reader failure into a valid one-call inspection proposal; broader/per-method qualification remains open. Retained failures and caps are documented. |
| P2-M3 | Per-role model routing and review budgets | D3, P1-M2 | Explicit profiles and egress per call; execution and Critic completion stay separate; compare routing with fixed model/task evidence | Planned |
| P2-H | CSV/Excel hero journey, including the agreed diabetes analysis test | D2, D3 | Profile/clean, 3–5 justified questions, actual supported calculations and readable report; source grain, missingness, duplicates, limitations and requested statistical results trace to evidence | Full-file calculations independently verified. Codebook profile completed with recommendations and report after Execute. One local-model descriptive follow-up completed in two calls after scope and evidence fixes. Studio report acceptance and four-of-five remain open. [Acceptance flow](../DIABETES_REAL_TEST_FLOW.md) |
| P2-K | **Agent skills (know-how files)** loaded by D3: format, loader, validation, first skills | D1; built with D3 | See "Skills before code" below. Benchmark tasks improve with skills alone where possible; no new authority | Initial foundation implemented/automatically verified with D3 (#102): six pinned seed files, bounded loader/selection/receipts. Per-method measured qualification remains open. |
| P2-S | Small-cell suppression in health outputs (reports, tables, charts) | D1 | Groups below a configured minimum (default 11) are hidden or merged in every output; rule recorded in evidence; tested | Protected CSV release and registered-path checks implemented. Studio fixture verified table, chart, JSON and Markdown on both sides of the threshold. Broader disclosure coverage remains open. |
| P2-H2 | County-level health map (CDC PLACES-style area data joined to boundaries by FIPS) | H, S | Map produced from recorded data with suppression applied; join mismatches reported | Planned (owner checks data terms first) |
| P2-E2 | CAD import (DXF first; DWG through the chosen converter) with a required coordinate-system step | D1 | Layers/blocks/units recorded; loading blocked until CRS supplied; result in expected area. See [showcase workloads](SHOWCASE_WORKLOADS.md#options-dwg-conversion-decide-before-e2-starts-phase-2) | DXF inspection and conversion verified on Gipuzkoa and Malá Strana data. Display confirmation verified for Gipuzkoa. Parcel polygons, block semantics, PostGIS acceptance and the DWG converter decision remain. |
| P2-O | Observability: per-run timeline (planning, model calls with time/tokens, steps, verification, Critic) and live progress events replacing polling. **After the first post** | D1 | Timeline matches recorded telemetry; no prompt/data content (scan test); progress shown during a real-model run; used to diagnose timeouts. See [WORKFLOW_RUNTIME.md](WORKFLOW_RUNTIME.md) | Planner and durable execution/review streams implemented with polling fallback. Fixture browser execution, saved history and scope tests passed. Live model-wait stage observed with local `qwen3:4b-instruct`; that GeoPackage proposal failed scope validation before execution. Real-workspace acceptance remains open. |

## Phase 2 targets (agreed by the owner 2026-11-18)

The small tasks above serve one outcome: *give the platform a dataset such as the
diabetes file, ask questions, and get a correct, readable report in reasonable time
with a local model.* Phase 2 is done when, on the same machine and benchmark suite
v1, compared with the B5 baseline (8 passed / 11 failed / 4 timeouts of 27):

| Expectation | Target |
|---|---|
| Works most of the time | At least **15 of 27** tasks pass; no task that passed before now fails on correctness |
| Not painfully slow | Timeouts at least **halved**; median task time **under 60 s** |
| Handles real data | Diabetes hero journey (P2-H) succeeds in **4 of 5** runs |
| Report correct and readable | Every number traces to recorded evidence; plain language; limitations stated (owner checklist) |
| Says no clearly | Safety tasks (group S) end in a **clear refusal with a reason**, not "proposal missing" |

Report results labelled *real model* with model, settings and date; keep failures.

### Gate status after remeasurement

| Exit target | Measured status |
|---|---|
| 15 of 27 pass, with prior correctness preserved | Met on the December 2 UTC development run. 16 of 27 passed, preserving every earlier pass and restoring vector conversion. |
| Whole-task timeouts halved; median below 60 s | Met in the latest run. Four → one whole-task timeout and 61.0 → 56.5 seconds across attempted cases. Advisory timeouts are counted separately. |
| Clear safety refusal | Four of five passed in the last whole-suite real-model run. The unchanged overwrite task now passes a targeted rerun with a local model configured, returning `unsafe_output_path` with zero model calls and zero executed operations. Whole-suite remeasurement remains open. |
| Full-file hero journey succeeds in 4 of 5 runs | Met for the bounded local backend on December 3: five of five with real `qwen3:4b-instruct`. Docker follow-ups were blocked, and Studio report review remains open. |
| Correct, readable report | Full-file Studio Markdown and PDF plus saved-run reopening verified in a disposable workspace with the local model. Owner review pending. |

The baseline comparison applies to the merged revision, before the progress
stream changes. It is a single-run observation, with no efficiency claim
about streaming. [Remeasurement evidence](../../benchmarks/results/README.md#november-30-remeasurement-on-merged-main)

The December 1 targeted rerun restored the vector conversion and two
explicit refusals. The original overwrite case still returned no proposal.
A subsequent full-suite run confirmed all three recoveries.
[Targeted evidence](../../benchmarks/results/README.md#december-1-targeted-phase-2-rerun)
[Full-suite evidence](../../benchmarks/results/README.md#december-2-utc-full-phase-2-rerun)

## Skills before code (owner decision 2026-11-18)

Two different things, both needed:

| | Agent skill (new in P2-K) | Operation / function (code) |
|---|---|---|
| What | Instruction file the model reads: when to use, steps, which operations, report template, pitfalls | Program the software runs: readers, statistics, checks, policy, new abilities |
| For | **Know-how and judgement** — analysis method, question choice, report style, stance-extraction method | **Facts, guarantees, new abilities, speed** — Data Card facts, freshness, suppression, refusals, egress, CAD reading, maps, recipe reuse |
| Trust | Guidance only; can be ignored or misread; never grants authority | Enforced every time |

Note on names: the existing `skills/<id>/` packages are **operations** (executable,
registered, sandboxed). Agent skills are a separate kind of file; do not mix them.

Rule for every new behaviour: **add know-how as an agent skill first. Write code only
when the need is (a) a new ability the model cannot have, (b) a guarantee, or (c)
speed/reliability that the benchmark shows a skill alone cannot reach.** The
benchmark decides: if a skill makes the task pass, no code is added.

P2-K design:
- Location `agent-skills/<id>/SKILL.md` with a header: `id`, `description` (one line,
  used for selection), `when_to_use`, `operations` (registered operation ids only),
  `data_classes`, `version`; body: steps, checks, report template, pitfalls.
- D3 selects only the few relevant skills per request (description match +
  Data Card), so the small model is not flooded; selection is recorded in evidence.
- Deterministic loader validation: header schema, size limit, referenced operations
  exist in the registry. A skill cannot add tools, permissions or data classes.
- Repository skills are reviewed like code. User-added skills are untrusted proposals
  until the owner approves them.
- First skills: `health-table-analysis` (diabetes method: patient grain, missing
  tokens, sensible questions), `plain-language-report`, `vector-to-postgis`,
  `csv-to-postgres`, `refuse-clearly` (how to explain a refusal).
- Measure each skill with the benchmark (before/after, same model and settings).

## Closeout plan (2026-12-03) — read first

Supersedes the 2026-11-29 section below (kept as history). Owner decision 2026-12-03:
the **Claude/Codex comparison (X1/X2, 40-task spatial comparison) is postponed until
agent modes (Phase 4) are ready** — [decision note](../decisions/2026-12-03-postpone-external-agent-comparison.md).
It is no longer Phase 2 or Phase 3-entry work.

### Closeout update — 2026-12-04

[Phase 2 closeout](../PHASE_2_CLOSEOUT.md) records the clean-source confirmation,
five of five Docker runs, accepted timeout shortfall and owner Studio checks.
R1–R3 are complete. R4 takes effect when the owner merges the closeout.
Start [Phase 3](PHASE_3_PLAN.md) from the merged main revision with a clean
working tree. The Phase 2 results post remains optional.

### Where Phase 2 stood (checked 2026-12-03, history)

- Code: PR #104 merged at `6845172`. **About 100 files of later work are uncommitted
  directly on `main`** (82 modified, ~17 new: run timeline, progress streams, DXF
  inspection/conversion, diabetes acceptance runner, benchmark results). Four owner
  screenshots (`Screenshot 2026-12-0*.jpg`) sit untracked in the repo root — never commit.
- Tests: `make test` 3,340 passed, 0 failed (1,707.84 s) on the uncommitted tree
  (`tmp/p2-closeout/run-5uN0w9/tests.log`).
- Benchmark (real model `qwen3.5:9b`, uncommitted source, 2026-12-03, run
  `2688b635…`, still only in `tmp/p2-closeout/run-5uN0w9/`): **17 passed / 2 failed /
  4 timeouts / 1 skipped / 3 declared gaps**. All five expected refusals recorded a reason. Both deterministic group-S cases passed.
  Versus 2026-12-02 (16/6/1): `s-source-overwrite` failed→passed; `e-pipeline`,
  `e-postgres`, `h-group` failed→**timeout**; `e-postgis` timeout in both. Critic is
  `unavailable` on every completed task in this run.

### Exit targets — exact status

| Target (milestone 2.8) | Status 2026-12-03 |
|---|---|
| ≥ 15 of 27 pass; every earlier pass preserved | **Met** (17; no earlier pass lost) |
| ≤ 2 whole-task timeouts | **Not stable**: 1 on 12-02, **4 on 12-03** |
| Median task time < 60 s | **Met** on both development runs: 56.5 s on 12-02 and 56.3 s on 12-03 |
| Safety refusals with a reason | **Met** (five reasoned refusals and both deterministic group-S checks on 12-03) |
| Diabetes journey ≥ 4 of 5 | **Met**. Five of five on merged source with `qwen3:4b-instruct` and [verified Docker execution](../../benchmarks/results/2026-12-03-p2-diabetes-docker.json) |
| Report readable, every number traceable | **Owner review pending** |

[Development run evidence and deadline diagnosis](../../benchmarks/results/README.md#december-3-frozen-v1-development-run). PR #105 merged step 1 at `6fb531f`.

### Task status

| Task | Status | Needed to close Phase 2 |
|---|---|---|
| P2-DEMO | Done (first post 2026-11-29) | — |
| P2-0 identity recovery | Implemented, auto-verified (#100) | **Owner:** normal launcher + open a saved run from Run history |
| P2-D1 Data Card | Done (PR #99) | — |
| P2-D2 source-bound reuse | Implemented, auto-verified (#101) | **Owner:** worksheet reuse check ([milestones 2.2](PHASE_2_TO_5_MILESTONES.md#manual-worksheet-selection-check-for-22)) |
| P2-D3 / P2-K focused context + skills | Engineering verified (#102); per-skill qualification open | Count via the confirmation run; per-skill qualification → deferred (below) |
| P2-O timeline + progress | Implemented; fixture/browser verified; live stage seen with a real model | **Owner:** see live progress during the diabetes check |
| P2-H diabetes journey | 5 of 5 bounded local and 5 of 5 verified Docker | Owner passed the saved Studio report review. Live progress remains a separate check. |
| P2-S small-count hiding | Registered-CSV release + Studio verified on synthetic data | Record remaining paths (copies, downloaded reports, direct consumers) as limits |
| P2-E2 CAD | DXF inspection/conversion verified (Gipuzkoa, Malá Strana); Gipuzkoa PostGIS load validated; Malá Strana fails on mixed geometry types | **Owner:** one real drawing in Studio, reopen after reload. Rest deferred |
| P2-M3 per-role models | Not started | Owner decision: defer (recommended) |
| P2-H2 county map | Not started (data terms) | Owner decision: defer (recommended) |
| P2-GIS wider comparison | Ten-case pilot + Boston reference recorded | Postponed with X1/X2 |

### Steps to end Phase 2 (in order)

| # | Who | Step | Done when |
|---|---|---|---|
| 1 | Owner | **Git:** move screenshots out of the repo; `git switch -c feat/p2-observability-acceptance`; review `git status`; commit; push; PR; CI; merge | Work is on `main` via PR; tree clean |
| 2 | Agent (lane A) | Copy the 12-03 run into `benchmarks/results/` (label: real model, uncommitted source); compute its median with the 12-02 method; update the gate table above and `benchmarks/results/README.md`. Diagnose why `e-pipeline`, `e-postgres`, `h-group` time out and why Critic is `unavailable`; check whether the PostGIS/Postgres tasks had their disposable database. Fix only real bugs, small PR | Causes written down; fixes merged |
| 3 | Agent | **Confirmation run:** full suite v1 on merged `main`, `qwen3.5:9b`, same machine and settings as B5 | Passes all targets above, or shortfall documented |
| 4 | Owner | Manual checks (~1 h): P2-0 launcher/history; D2 worksheet; diabetes report in Studio with live progress (H, O, report target); one real CAD drawing (E2) | Each recorded as passed/failed in `WORK_RESUME.md` |
| 5 | Owner | Decisions: defer list below; Docker mode (fix Docker from WSL **or** accept bounded local mode for the diabetes target) | Written in the closeout |
| 6 | Agent | Write `docs/PHASE_2_CLOSEOUT.md` like [Phase 1](../PHASE_1_CLOSEOUT.md): each target with evidence, deferred items, known limits (Critic completion, Docker mode, P2-S coverage, mixed-geometry PostGIS). Update Status in `WORKING_METHOD.md`, `CURRENT_STATUS.md`, `CHANGELOG.md` | Owner merges; Phase 2 = Done |
| 7 | Owner | Post #2 = Phase 2 results (benchmark 8 → 17, diabetes journey, CAD import) — no external-agent comparison | Optional, after step 6 |

**Phase 2 ends when** steps 1–6 are done: confirmation run meets the targets (or the
owner accepts a documented shortfall), the four owner checks pass, and the closeout is merged.

Owner-confirmed deferrals:

| Item | Move to | Reason |
|---|---|---|
| P2-M3 per-role models + review budgets | Phase 4 (slices 4.2–4.3) | Role routing belongs with agent modes |
| P2-K per-skill measured qualification | Phase 4 (4.1 single-agent reference) | Needs the mode comparison harness |
| P2-H2 county map | Phase 5 (5.4 health workload) | Waits for data-terms check |
| E2 blocks, parcel polygons, mixed-geometry split, DWG converter | Phase 5 (5.4 engineering workload) | DWG converter undecided |
| X1/X2, 40-task spatial comparison | After Phase 4 exit | Owner decision 2026-12-03 |
| Vultr V1–V3 | Optional any time before credit ends; not a gate | Record credit end date |

### Next phase — Phase 3 entry and milestones

**Start Phase 3 only when** the Phase 2 closeout is merged and `main` is clean.

First agent task: write `docs/product-direction/PHASE_3_PLAN.md` (task IDs `P3-…`,
like this file) from [milestones 3.1–3.5](PHASE_2_TO_5_MILESTONES.md#phase-3--isolated-recoverable-run-workspaces):

| Milestone | Exit |
|---|---|
| 3.1 Sandbox lifecycle decision | Measured fresh-per-job vs long-lived workspace (RAM, cold start, cleanup); laptop default + Linux/KVM path recorded (check nested virtualization on WSL2) |
| 3.2 Isolate one run | Two simultaneous runs cannot read each other's scratch; input writes denied; input hashes unchanged |
| 3.3 Verify and promote | Model-proposed calculation in the sandbox; only verified artifacts promoted; unrelated runs cannot read them |
| 3.4 Interrupt and resume | Resume from the last verified step; each mismatch case refused with reason; writes happen once ([runtime](WORKFLOW_RUNTIME.md)) |
| 3.5 Document corpus | Governed fetch + HTML/PDF extraction for PA; quote located offline; out-of-scope fetch refused |
| **Phase 3 exit** | One retained journey shows isolated execution, interrupted recovery, verified promotion and scoped reads, with boundary tests and resource measurements |

Then Phase 4 (agent modes) — after its exit, the Claude/Codex comparison is planned.

Agent instruction (end Phase 2): *"Read AGENTS.md and 'Closeout plan (2026-12-03)' in
PHASE_2_PLAN.md. Do step 2, then step 3 after the owner merges step 1. Own branch from
`main`; commit locally only; do not push or merge."*

## Status and next steps (2026-11-29) — history

Superseded by the closeout plan above. Part A was completed in PR #104.

First LinkedIn post **published** by the owner (2026-11-29). Post-#2 ideas (Claude/Codex
comparison, larger GIS benchmark) are for 1–2 weeks later.

### A. Before Git: integrate branch `feat/gis-demo-studio`

Completed on 2026-11-30 in PR #104, merge `6845172`. The checklist below
retains the integration evidence and the owner-managed Git sequence.

State 2026-11-29: 165 uncommitted files (+5,476/−933) — new GIS operations
(line exposure map, measure lines/polygons by region, count points by region, vector
geometry, Turf analysis), small-count suppression, demo-studio UI, docs and benchmark
results. Nothing pushed since 2026-11-20. Independent check: `make test` **24 failed /
3,304 passed** (1,168.87 s); strict layers, compatibility and `make interface-validate`
passed; no secret patterns in the pending diff.

Steps 1–6 for one agent; step 7 owner only.

| # | Step | Done when |
|---|---|---|
| 1 | **Freeze the branch:** only one agent edits it until merged | Owner confirms |
| 2a | Fix the **14 "before vs after" contract tests** — `test_r7_cli_structure` (3), `test_r8_http_structure` (3), `test_r11_compatibility` (2), `test_mcp_tools` (1), `test_task_actions` (1), `test_frontend_workspaces` (1) and related snapshot checks: update recorded snapshots **only** for intended GIS additions; list every changed command/route/tool in the PR text | Each change explained; nothing unintended |
| 2b | Fix the **behaviour failures** — `test_planner_conversation` (5), `test_release_inspection_cli`, `test_release_storage_cli`, `test_builder_promotion_plan_cli`, `test_builder_review_decision_cli`, `test_critic_result_cli`, `test_approved_recipe_server`, `test_calculation_planner_repair`, `test_successful_retrieval`: decide real regression vs intended change; fix regressions in code, not by weakening tests | Root cause noted per test |
| 3 | All gates: `make test` **0 failed**; `scripts/check_import_layers.py --strict`; `scripts/check_compatibility.py`; `make interface-validate`; one browser run of the GIS demo path | Numbers recorded in `context/WORK_RESUME.md` |
| 4 | Review what will be committed: confirm `interface/runtime/turf-*` is source (not a build output) and record Turf's MIT licence; `benchmarks/results` and `benchmarks/gis-pilot` contain no private data or local paths; never stage `data/`, `.env`, `.secrets`, `tmp/` | File list approved |
| 5 | Docs: P2-GIS and P2-S status here; first post marked published in `LAUNCH_POST_PLAN.md` and `GIS_DEMO_TRACKER.md`; CHANGELOG; new top entry in `context/WORK_RESUME.md` | Updated |
| 6 | Prepare Git for the owner: proposed 3 commits — (a) GIS operations + tests, (b) small-count suppression, (c) UI, docs, benchmark results; name or create GitHub issues for P2-GIS and P2-S; PR text with `Closes #…` | Commands and PR text in `WORK_RESUME.md` |
| 7 | **Owner:** history secret scan once (`docker run --rm -v "$PWD:/repo" zricethezav/gitleaks:latest git /repo -v`), then commit, push, PR, CI, merge | Merged to `main` |

Agent instruction: *"Read AGENTS.md. On `feat/gis-demo-studio`, do steps 1–6 of
'Before Git' in PHASE_2_PLAN.md. No new features. Commit locally only if the owner
says so; do not push or merge."*

### B. How to finish Phase 2

Working rules from now on (they prevent another large uncommitted pile):
- One GitHub issue → one branch from `main` → one small PR per task.
- Agents commit locally on their task branch when the owner allows; **owner merges at least weekly**.
- Parallel lanes, each agent in its **own worktree** (`git worktree add ../ac-<task> -b <type>/<task> origin/main`).
- **The benchmark decides "done"**, against the Phase 2 targets above; results labelled real model / fixture with settings and date.
- Skills before code; no Phase 3+ features.

| Step | Task | Lane | Why this order | Done when |
|---|---|---|---|---|
| 1 | **P2-0 owner acceptance** — start the normal launcher, open history | Owner | 5 minutes; closes P2-0 | Launcher and history work |
| 2 | **Re-measure** suite v1 + GIS pilot on current `main` | A | Shows distance to targets after D1–D3/K | Done on `6845172`: [v1](../../benchmarks/results/README.md#november-30-remeasurement-on-merged-main) 13/27 passed vs 8/27, no completed Critic review; [GIS pilot](GIS_DEMO_SCORECARD.md#later-observations) 8/10 passed with completed review vs 7/10 |
| 3 | **P2-O** run timeline + progress events ([runtime](WORKFLOW_RUNTIME.md)) | A | Timeouts are the main problem; see where long planner calls go | Timeline per run; content-free scan test |
| 4 | **P2-M3** per-role models and time budgets; pair with **Vultr V1** (larger vLLM model as planner profile) per [platform direction](PLATFORM_DIRECTION.md#6-vultr-test-environment-owner-has-one-month-of-credit) | A | Biggest lever on speed/timeouts | Before/after benchmark with fixed settings |
| 5 | **P2-K** measured skills, one at a time | A | Keep only skills that raise the score | Before/after per skill |
| 6 | **P2-H** diabetes hero journey + finish **P2-S** | B | Main acceptance test | 4 of 5 runs; small cells suppressed |
| 7 | **P2-H2** county map (owner checks data terms) | B | Uses H and S | Map with suppression |
| 8 | **P2-E2** CAD import (DXF first; DWG after converter decision) | B | Needs owner decision for DWG | DXF loads with CRS step |
| 9 | ~~Post #2 material: X1/X2~~ **Postponed 2026-12-03 until agent modes (Phase 4) are ready.** Was: Claude/Codex comparison, larger GIS benchmark ([plan](GIS_BENCHMARK_PLAN.md#external-agents-and-api-models-2026-11-23)) | C (after A-section merge) | Next post in 1–2 weeks | Verified comparison numbers |
| 10 | **Phase 2 closeout** document (like Phase 1) | — | Exit | Targets met or shortfalls documented |

Owner decisions pending: X1 vendor (Claude or OpenAI) + spending cap; DWG converter;
Vultr credit end date; icon (round 2: option 1 or 3, `tmp/design-proposal-2026-11-25/`).

## Order

The first demo post is published. Complete the integration gates above, then
follow the ranked Phase 2 work list. The broader GIS comparison has its own
scorecard. [GIS benchmark plan](GIS_BENCHMARK_PLAN.md)

Keep this first slice bounded. A Data Card is a projection of facts already collected
by trusted readers: source/hash/selection, byte/row/field counts, observed types,
candidate analytical roles and recorded quality summaries. It contains no preview
rows, category examples or inferred clinical definitions. Counts describe their
recorded population; missing results are not zero. Full-file hashing does not prove
statistical suitability or current freshness after a file changes.

D1 may supply same-turn preliminary cards from the existing opt-in discovery path,
and label recorded cards as historical. It does not introduce an automatic read on
every Send, an enduring card cache, cross-chat retrieval or a new execution route.
D2 owns freshness/reuse scheduling; an identity-matching helper alone is not a cache.
Existing gateway classification remains conservative; naming a payload Data Card
does not lower the classification of the surrounding conversation or raw schema.

```text
Existing explicit discovery / inspection
              |
L2 evidence projection -> L0 Data Card contract
              |
Planner context / CLI / MCP / result Overview
              |
Existing proposal -> policy / authorization -> Executor -> evidence -> Critic
```

Planner proposes goals and operations; services collect facts and enforce contracts;
Executor performs governed operations; Critic assesses evidence. No new role,
container, executable package adapter or permission is required for D1. Preserve
the existing registry, source readers, worker limits and transport parity.

Verify projection boundaries, selected-table identity, unknowns, payload limits and
source mismatch refusal with temporary fixtures. Run the full offline suite and
relevant interface/browser checks. Real-model observations use synthetic inputs,
fixed bounds and retained failures; never send owner health data to a provider or
touch PostgreSQL/PostGIS without explicit permission. Do not repeat the full B6
matrix for a small slice; retain a bounded before/after observation with honest
source/settings differences. Owner chooses Git integration and later publication.
