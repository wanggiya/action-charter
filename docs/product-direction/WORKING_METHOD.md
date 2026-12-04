# Working method and delivery plan

Recorded 2026-11-02. This replaces the numbered-checkpoint workflow for new work.
It applies to every contributor, human or AI agent. Read the
[product direction README](README.md) first; this file says **how** we get there and
**in what order**.

## Why the checkpoint system is retired

Checkpoints (CP16 → CP29, about 116 files in `docs/development/checkpoints/`) delivered
strong governance, but a checkpoint could be "accepted" while the questions that matter
stayed open: real local-model reliability, speed, non-expert usability and whether
learning helps. Scope also kept widening (CP17 alone had 51 sub-checkpoints).

| | Old: checkpoints | New: phases + benchmark |
|---|---|---|
| Unit of progress | Numbered checkpoint | Phase with one measurable exit criterion |
| Definition of done | Tests pass + acceptance doc | Exit criterion met; benchmark result where applicable |
| Evidence | Mostly fixture/fake-model tests | Benchmark suite on the real local model |
| Scope | Additive features | Feature freeze + one hero journey |
| Docs | Diary-style logs | One living status page, guides, short decision notes |
| Work tracking | Checkpoint plan docs | GitHub issues + small PRs |

Existing checkpoint files stay as history. **Do not create new `CHECKPOINT*.md` files.**

## Delivery steps (in order)

Do not start a step before the previous one meets its exit criterion, unless the owner
says otherwise. Update the **Status** column when a step changes state.

**Phase 1 detail (structure, tasks, agent rules): [PHASE_1_PLAN.md](PHASE_1_PLAN.md).** Phase 0 closeout tasks P0-C1…C4 are listed there.

**Before Phase 3 (updated 2026-12-03):** the Claude/Codex comparison (X1 API profiles, X2 external-agent check, 40-task spatial comparison) is **postponed until agent modes (Phase 4) are ready** — [decision](../decisions/2026-12-03-postpone-external-agent-comparison.md). Vultr tests (V1–V3) are optional, not a gate — see [PLATFORM_DIRECTION.md](PLATFORM_DIRECTION.md). Phase 2 closeout steps and the Phase 3 entry gate: [PHASE_2_PLAN.md — Closeout plan](PHASE_2_PLAN.md#closeout-plan-2026-12-03--read-first).

Workloads and editions: [showcase workloads decision](../decisions/2026-11-06-showcase-workloads-and-editions.md) (2026-11-06).
Order set by the [own-platform decision](../decisions/2026-11-02-own-platform-direction.md) (2026-11-02)
and the [model-provider decision](../decisions/2026-11-03-model-providers.md) (2026-11-03).
Progress notes do not belong in this file: put them in `context/WORK_RESUME.md`, and
only change the Status columns here.

| Phase | Goal | Exit criterion | Status |
|---|---|---|---|
| 0 | Consolidate (no new features): Phase 0 tasks below + [restructure steps R1–R11](RESTRUCTURE_PLAN.md) | Full `make test` passes; repo root contains source only; layer check has no violations. PA1: capture election sources now (data only, see [workloads](SHOWCASE_WORKLOADS.md)). | Done — P0-C closeout merged in PR #85 (c03f11d). PA1 source capture remains owner data-only follow-up. |
| 1 | Baseline benchmark + model providers ([M1–M2](MODEL_PROVIDERS_PLAN.md)) | Provider profiles, credentials and the data-egress gate pass their tests; 20–30 realistic tasks on synthetic sensitive-style data, one command, real local model; measures correctness **and** efficiency (model calls, tokens, time, resources); baseline recorded. Tasks drawn from the [showcase workloads](SHOWCASE_WORKLOADS.md) H, E1/E3, PA gold set, G1. | Engineering closeout integrated in PR #99 (#97) — B1–B5 merged in PRs #89/#92; M1 (#93) and M2 (#94) implemented/verified, merged in PR #99. M3c (#95) local checks verified across six modes; remote hosts/vendors unqualified. B6 (#96) shared usage summaries, safe failure recovery and saved-profile comparison implemented/verified. Broader measurements:54 observations/27 matching recorded pairs; each installed model4 passes/7 failures/10 timeouts/3 skips/3 gaps. Bounded failure findings verified; full3,098-test regression, interface and strict/compatibility checks passed. B6 implemented/verified; P1-X maps all exit criteria with retained failures and limits. [Closeout](../PHASE_1_CLOSEOUT.md). [Evidence](../../benchmarks/results/2026-11-17-b6-broader-matrix.md) |
| 2 | Data Card + efficiency (incl. per-role model routing, M3); hero journey | Data Card shown to agents and users before work; deterministic routing/recipe reuse; hero journey (CSV/Excel → profile/clean → 3–5 plain-language questions → readable report) meets owner-agreed targets; fewer calls and less time at equal or better correctness. Hero journey = health workload H (diabetes + county map); CAD (DXF/DWG) import E2. | **In progress — closeout stage (2026-12-03).** Done: D1 (PR #99), P2-0 (#100), D2 (#101), D3/K engineering (#102), GIS integration + first post (PR #104), P2-O timeline/progress, P2-S registered-CSV release, DXF inspection/conversion. Measured (real `qwen3.5:9b`, uncommitted source): 17/27 pass, no earlier pass lost, 6/6 safety refusals; timeouts not stable (1 on 12-02, 4 on 12-03); diabetes journey 5/5 in bounded local mode. Open: ~100 uncommitted files on `main`, confirmation benchmark run, four owner checks (launcher/history, worksheet reuse, diabetes report, real CAD), deferral decisions (M3, H2, per-skill K, E2 remainder), closeout doc. Tests: 3,340 passed. [Closeout plan](PHASE_2_PLAN.md#closeout-plan-2026-12-03--read-first) |
| 3 | Run workspaces | Per-run process/outcome areas with snapshots; promotion only by verification; governed read access for other agents; sandbox boundary tests pass. **Decide first:** fresh sandbox per job (current plan) vs long-lived MicroVM workspace per agent; Docker on laptops, MicroVM on Linux servers with KVM (not available on macOS; needs nested virtualization on WSL2); measure memory per sandbox against the laptop budget. Document corpus and governed web fetch for PA. Also: verified resume from the last verified step, suspend for approval mid-run, live graph status, declared branches ([runtime](WORKFLOW_RUNTIME.md)). Breadth strategy: own sandbox code worker with verified promotion ([platform direction](PLATFORM_DIRECTION.md#3-workers-one-control-layer-several-kinds-of-worker)). | Not started. Starts when the Phase 2 closeout is merged; first task is `PHASE_3_PLAN.md` from [milestones 3.1–3.5](PHASE_2_TO_5_MILESTONES.md#phase-3--isolated-recoverable-run-workspaces), beginning with 3.1 sandbox lifecycle decision. Existing pieces: read-only resume assessment, Docker worker sandbox |
| 4 | Agent modes | Single-agent default and multi-agent mode on one runtime; multi mode enabled by default only where the benchmark shows it helps. PA policy-analysis demo is the multi-agent showcase. Single-agent is the Personal default; multi-agent is the Platform mode. | Not started. Will also take deferred P2-M3 (per-role models) and per-skill P2-K qualification if the owner confirms. The Claude/Codex comparison waits for this phase's exit |
| 5 | Frontend redesign + Linux Personal package | Guided and Studio modes; non-expert installs and finishes the hero journey without help. Personal edition runs H, E, PA, G1–G2. Also: streamed report/chat text, polished graph view. | Not started as a phase. **Pre-work exists:** Studio alternate frontend (`/?ui=studio`: Ask, Data, Plan & approve, Results, Run history, light/dark, Governed Flow icon, palette from the 2026-11-25 proposal) used for the demo. Not enough for the exit: no Guided mode; standard UI is still the default; icon/brand not finally chosen; design tokens not applied across the standard UI; no streamed text; no package; no unassisted-user test |
| 6 | Interop (incl. other model API styles, M4) | External agents (Claude Code, Codex, …) use our governed tools via MCP; optional external models via the gateway; one benchmark task completed this way. Also: external agents (Codex, Claude Code) as optional sandboxed workers; GIS checker as MCP tool. | Not started. Planned home of the postponed Claude/Codex comparison (X1/X2) after Phase 4 exit. X2 scorers and isolated layout already fixture-verified (2026-11-23) |
| 7 | Server profile (incl. shared model gateway, M5) | Headless runs, queue, scheduler, PostgreSQL, login; a scheduled job runs unattended for a week. Platform edition; grid ingest G3 is the unattended-week job. Also: resume after server restart via the queue; optional OpenTelemetry export (content-free by default). Docker Compose first, then Kubernetes ([design](PLATFORM_DIRECTION.md#7-kubernetes-design-phase-7-target)). | Not started. Design only ([Kubernetes](PLATFORM_DIRECTION.md#7-kubernetes-design-phase-7-target), [server autonomy](SERVER_AUTONOMY_DESIGN.md)); optional Vultr V3 k3s prototype |
| 8 | Autonomy and evolution | Policy autonomy levels L0–L4; recipe learning promoted only after beating the benchmark; rollback tested. Grid monitoring G4–G5 is the first registered automation. | Not started. Design only; experimental model approver not implemented |

2026-11-02 compatibility fix alongside P0-2: execution versus standalone Critic-review
labels/statuses and explicit review budget verified: 2,275 backend tests, interface
validation and isolated fixture browser/API/CLI/PTY passed. See
[diagnostics](../REQUEST_DIAGNOSTICS.md#execution-and-outcome-review-distinction-2026-11-02).
This does not complete P0-2 or add a processing capability.

Inspection wording follow-up: normalize the user's explicit read-only metadata lead-in
across existing parser/source checks; keep complete-request matching and send policy.
Verified: 2,287 backend tests, interface validation and isolated fixture browser/API/CLI/PTY
passed, including the exact user wording. No new processing operation or checkpoint.

Inspection-source bug fix: bounded follow-ups resolve active inputs or ask a question;
shared format guards cover plan/edit/recipe/runtime boundaries. Decoder focus preserves
capability metadata. [Evidence](../INSPECTION_SOURCE_COMPATIBILITY.md): 2,317 tests,
interface validation and relocated fixture browser/API/CLI/PTY passed. No new processing capability, agent or checkpoint.

### Step 1 tasks (Phase 0)

2026-11-03 bug fix: complete inspection clarification response diagnostics, including
read-only compatibility for older chat/receipt responses; shared equivalent read-only
wording. No new capability or phase. Verified: 2,327 tests (621.88 s), interface
validation and isolated fixture browser/API/CLI/PTY passed. See
[inspection guide](../INSPECTION_SOURCE_COMPATIBILITY.md).

Each task is one branch and one PR. Tasks marked "after" depend on another task.

| ID | Task | What it achieves | Status |
|---|---|---|---|
| P0 bug #81 | Complete recorded inspection quality reports | Existing inspection/report contract coverage | Implemented/automatically verified: 2,816 full-suite tests (785.18 s), final 10 report checks, frontend/strict gates and isolated browser/API/CLI/PTY passed. Owner reported report acceptance in the conversation; no new measured model/data benchmark. [Scope and validation](../INSPECTION_QUALITY_REPORTS.md); no historical rewrite, inference or authority change. |
| P0-1 | Move checkpoint docs to `docs/development/checkpoints/`; group `postgis_*`/`geoserver_*` under subpackages | Readable docs tree | Done (PR #59) |
| P0-2 | Move runtime folders (`builder-*`, `recipe-runs`, `traces`, `plans`, `approvals`, …) under one workspace root, configurable by setting | Repo holds only source; prerequisite for packaging and Windows | Done: [workspace and offline cutover](../WORKSPACE_STORAGE.md); 2,388 tests (666.49 s), frontend/Compose validation and relocated fixture browser journey passed; source-only exit proved on a disposable migrated project. Owner checkout adopted before P0-C closeout; source-only verification now passes ([closeout](../P0_CLOSEOUT.md)). |
| P0-3 | Merge the PostGIS promotion/rollback packages into one plan → approve → execute → verify → rollback lifecycle | Reusable pattern for L3 production writes | Done: [issue #60](https://github.com/wanggiya/action-charter/issues/60), [shared lifecycle](../POSTGIS_LIFECYCLE.md); 2,419 tests (672.35 s), 193 focused checks, frontend/Compose and relocated fixture browser journey passed. Live acceptance remains owner-controlled. |
| P0-4 | Shared task-actions layer used by `interface_api`, CLI, chat and MCP | One code path; Guided/Studio/Admin/REST become thin adapters | Done: [issue #61](https://github.com/wanggiya/action-charter/issues/61), [shared actions](../TASK_ACTIONS.md); 2,447 tests (688.52 s), frontend validation and relocated fixture browser/API/CLI/PTY passed. Import-boundary and compatibility checks pass; no live DB/model acceptance. |
| P0-5 | Storage repository interface (SQLite implementation now) — after P0-2 | Editions differ by config, not code | Done: [issue #62](https://github.com/wanggiya/action-charter/issues/62), [repository contracts](../STORAGE_REPOSITORIES.md); 2,480 tests (732.26 s), frontend validation and relocated fixture browser/API/CLI/PTY passed. Local adapters only; specialized authority/evidence/ranking stores remain separate. |
| P0-6 | Split `interface/src/App.tsx` by workspace (Planner / Graph / Results / Settings) with a state store | Room to add Guided mode | Done: [issue #63](https://github.com/wanggiya/action-charter/issues/63), [implementation](../FRONTEND_WORKSPACES.md); composition shell, workspace controllers/views and provider-scoped store. 2,483 tests passed (938.96 s), frontend validation and four isolated fixture browser journeys passed with zero page errors. |
| P0-7 | Trim/archive `context/PRODUCT_ROADMAP.md` below the 128 KB context-load limit | Planner context keeps loading | Done: [issue #64](https://github.com/wanggiya/action-charter/issues/64); active roadmap below 15 KB, complete linked snapshot with original-byte/hash verification; 545 local links/151 fragments and 12 context checks passed. Full make test: 2,483 passed (682.93 s, 13 existing spatial warnings). Context-pack builder does not currently include the roadmap; no runtime loading change. |
| P0-2b | Workspace follow-up: ownership by **project ID** instead of source-checkout path (servers run installed code with many projects); one layout configuration object replacing the scattered `GEOAGENT_*_ROOT` variables (with R2); migrate the owner's real checkout with the offline migration tool after a backup | Server-ready workspace identity; Phase 0 exit met on the real checkout | Done locally: R2 configuration and #79 stable identity implemented/automatically verified; owner completed offline adoption before this closeout. Read-only verification reports stable binding, migration complete and source-only root. Normal saved-state changes mean changed_since_migration, not a newly certified backup. [Closeout evidence](../P0_CLOSEOUT.md). Cross-filesystem source/container provisioning remains future work. |
| P0-5b | Storage follow-up: bring the stores still outside the contracts behind them — approval/authority records, evidence, lifecycle records, write-policy ownership (`write_policy.py`), recipe ranking (`recipe_catalog/successful.py`) — as an **append-only ledger contract** where applicable; add a **concurrency contract** (transactions/row locks, idempotency) that a PostgreSQL implementation must meet | Complete interface, so the server profile is a new implementation, not a redesign | Done: [#77 contracts](../LEDGER_CONTRACTS.md), automatically verified and merged in PR #82 with owner-reported overall acceptance. Host-local leases/local adapters only; no remote backend or live-database acceptance claimed. |
| R-series | Remaining [restructure steps](RESTRUCTURE_PLAN.md): **R1 first** (real layer test), R2 (one platform configuration), R5 completion (CLI through task actions), R7 (`cli.py`), R6 moves, **R12 server seams** | Clean layers; server seams in place | Done: R1–R8 delivered; [R9/R10 reconciled](../LEDGER_CONTRACTS.md#r9-and-r10-reconciliation) against P0-3/P0-6; #77 specialized ledgers, #78 local execution context/services and #80 compatibility retirement merged in PR #82. Owner-reported overall manual acceptance recorded in that PR; individual IDs/timings absent and optional write test not separately reported. 290 retired adapters, 117 retained public/schema/SDK boundaries; literal zero compatibility paths not claimed. [Acceptance](../R_SERIES_ACCEPTANCE.md#acceptance-record), [P0 closeout](../P0_CLOSEOUT.md). |

Follow [GENERALIZATION_AND_CONSOLIDATION_PLAN.md](../GENERALIZATION_AND_CONSOLIDATION_PLAN.md)
for moves: trace callers first, move one responsibility at a time, keep external
contracts and historical digests compatible.

## Rules for every task

### Before starting
1. Read [AGENTS.md](../../AGENTS.md) and the "Status" columns above.
2. Check for overlapping work: `gh pr list`, `git branch -a`, and open issues. Do not
   start a task another agent has claimed. If tasks touch the same files, coordinate
   through the owner.
3. Claim the task: open or assign a GitHub issue named after the task ID
   (e.g. `P0-2: workspace state root`), or ask the owner to.

### While working
- Branch from up-to-date `main`: `<type>/<task-id>-<short-name>`, e.g.
  `cleanup/p0-2-workspace-root`, `feat/s2-benchmark-suite`.
- Keep the PR small and focused on one task. No unrelated refactors or features.
- **Feature freeze during Step 1:** no new capabilities, operations, agents or UI
  features. Bug fixes are allowed.
- Keep the core principle: models propose; deterministic software authorizes,
  executes, validates and records evidence. (Experimental model approver: only per
  the [design](SERVER_AUTONOMY_DESIGN.md#model-participation-in-authorization), Phase 8.) Never weaken a safety check to make a
  task easier.
- **Skills before code** (owner decision 2026-11-18): add know-how (methods,
  question choice, report style) as an agent skill file first; write code only for a
  new ability, a guarantee, or speed/reliability the benchmark shows a skill cannot
  reach. Details: [PHASE_2_PLAN.md](PHASE_2_PLAN.md#skills-before-code-owner-decision-2026-11-18).
- Do not commit, push, touch live databases or edit secrets unless the owner asks.

### Evidence and definition of done
A task is done when:
1. `make test` passes (state the count and duration in the PR).
2. The task's own exit check is shown (e.g. `ls` of the repo root for P0-2).
3. From Step 2 onward: benchmark results before and after, on the real local model,
   for any change that affects planning, execution or results.
4. Evidence is labelled honestly: **fixture/fake-model** vs **real local model**
   (state model name, timing, token counts). Never present fixture results as
   real-model evidence.
5. Docs are updated as below, and the Status column in this file is updated.

### Documentation updates
- `context/CURRENT_STATUS.md`: edit the current overview **in place** so it stays short
  and true. Do not append diary entries.
- `context/WORK_RESUME.md`: a few lines on what is in progress and what is next,
  replacing stale lines rather than stacking new ones on top.
- User-facing change: update the relevant guide and `CHANGELOG.md`.
- Architecture decision: add a short decision note (context, decision, consequences)
  to `docs/decisions/` named `YYYY-MM-DD-<topic>.md` (create the folder with the
  first note).
- Follow [DOCUMENTATION_GUIDE.md](../DOCUMENTATION_GUIDE.md) for where things belong.

### PR description template
```
Task: <ID and name>  (closes #<issue>)
What changed:
Why (link to this plan / decision note):
Evidence:
  make test: <passed/failed count>, <duration>
  Exit check: <command + result>
  Benchmark (Step 2+): <before → after, model, real or fixture>
Not done / limits:
```

## Open decisions for the owner

These block or shape later steps. Record the answer as a decision note when made.
- Accept or change the [editions and interfaces](EDITIONS_AND_INTERFACES.md)
  recommendation (currently "not formally accepted").
- Product identity: repo `geoagent-skill-harness` vs product "ActionCharter";
  GIS as the niche or as one plugin.
- Benchmark success and time targets for Step 3.
- First target market for the pilot (health research or public-sector GIS).
