# Phase 3 — status and finish plan (2026-12-17)

Read with [PHASE_3_PLAN.md](PHASE_3_PLAN.md). This file says **where Phase 3 is and
the shortest honest path to its exit**. It is kept separate so it does not conflict with the
uncommitted edits to `PHASE_3_PLAN.md` on the integration branch. Scope cuts marked
*proposed* need the owner's confirmation (section 4).

## December 22 integration update

The dispatch worktree has two local preservation commits, `72451cf` for
the worker runtime and lifecycle decision, and `45c2e49` for code execution
and Studio integration. The local `.venv` link remains outside Git.
The public README matches the merged main branch. The owner push is pending.

The strict import-layer check, compatibility audit and interface typecheck
and build passed. The full Python suite started against the integration
worktree. Its result is pending.

For the PR split, use the current main branch as the base. Land the run
workspace and Docker adapter first. Put code-worker image admission in the
code execution PR because it depends on the code-step contract. Keep the
standalone review and published artifact reader with that PR. Put ordered
continuation and the multi-step Studio screen in the resume PR. The first PR boundary was checked in an isolated tree based on
`origin/main` at `fbc7534`. It applies the ten workspace and runtime paths
from `80db0d5..72451cf` and leaves `resolve_code_image` for the code
execution PR. The strict layer audit, compatibility audit, and 28 focused
workspace and compatibility tests passed. The later PR boundaries still
need their own validation.

## 1. Where the work is (checked 2026-12-17)

- `main` (`fbc7534`) has **no Phase 3 code merged**. PR #120 (README + Studio
  walkthrough) is the only merge since the Phase 2 closeout.
- All Phase 3 work is on **one integration branch, `feat/p3-5-code-dispatch`**,
  checked out at `tmp/p3-recovery/dispatch`. It has 3 commits (P3-2 run workspace) plus
  **73 uncommitted files** (+1,686/−183 in tracked files, plus many new modules).
- **Risk:** `tmp/` is ignored by git. Seven earlier worktrees under `/tmp` have already
  disappeared. Uncommitted work there can be lost.
- The P3-1 lifecycle measurement commit `911df27` is no longer on any branch. Its script and
  decision were copied into the integration branch.
- No completed full `make test` on the integration branch yet. The last log kept only the
  startup line. The recovered runtime earlier passed 3,354 tests.

| Task | State on the integration branch |
|---|---|
| P3-0 kickoff | Done: issues #108–#119 |
| P3-1 sandbox decision | Done in substance: owner chose **fresh Docker runc per job** for the laptop. The decision note must be committed. MicroVM not measured (deferred to Phase 7) |
| P3-2 run workspace | Committed: manifests, input snapshots, private scratch, retention of rejected scratch |
| P3-3 runtime adapter | Implemented: Docker runtime, staging, diabetes 5/5 still passes |
| P3-4 boundary suite | **Partial**: checks spread across tests. No single suite covering every listed attack |
| P3-5 code step | Implemented: contract, policy, review, dispatch, code-worker image, Planner Python lane, agent skill. **Real-model gap:** `qwen3.5:4b` timed out while drafting; `qwen3:4b-instruct` saved a proposal that failed the exact-proposal check |
| P3-6 verify/promote/grant | Implemented with fixtures: promoter with provenance, named-run grants, rejection receipts, shared Studio/CLI/MCP reader |
| P3-7 resume | **Partial**: reservation recovery, Python step chains that pause at approval and continue, row-count branches, artifact dependencies (fixtures + real Docker). Open: mixed typed + Python continuation, Studio multi-step controls |
| P3-8 document corpus | **Not started** |
| P3-9 Studio/CLI view | Partial: Studio Results shows verified code outputs, provenance and download |
| P3-10 benchmark v2 | **Not started** |
| P3-11 closeout | Not started. A release checklist exists (`PHASE_3_SHOWCASE_RELEASE.md` on the branch) |

## 2. Finish plan (in order)

| # | Who | Step | Done when |
|---|---|---|---|
| F1 | Agent, then owner | **Save the work today.** In `tmp/p3-recovery/dispatch`, commit the 73 files on `feat/p3-5-code-dispatch` in logical commits; owner pushes the branch to GitHub (a backup, not a merge). Commit the P3-1 decision note. Never commit `.venv` | `git status` clean in the worktree; branch on origin |
| F2 | Agent | Full gates on the branch: `make test`, strict layers, compatibility, `make interface-validate` | All pass; counts recorded |
| F3 | Agent, then owner | Split into **three PRs** and merge in order: (a) P3-1/2/3 workspace + runtime + decision; (b) P3-5/6/9 code step, promotion, grants, Studio/CLI/MCP reader; (c) P3-7 resume slices | Merged to `main`; branch retired |
| F4 | Agent | **P3-4 boundary suite** in one test module, against real Docker: cross-run scratch read, input write, network egress, symlink/path escape, fork/memory/disk exhaustion, oversized output, kill mid-run with cleanup, host path leak | 100 % blocked; listed in the closeout |
| F5 | Agent | **Real-model code step.** Fix the exact-proposal failure with `qwen3:4b-instruct`, using skill or template first ("skills before code"). Then use `qwen3.5:9b` for the benchmark | One real-model proposal reviewed, executed, verified, promoted |
| F6 | Agent | **Benchmark v2 (reduced):** v1 + group C (6 code tasks, including `h-join` and `h-quality`), group B (boundary), group R (resume). Real `qwen3.5:9b` run; v1 not below 17 passes | Results file + README section |
| F7 | Owner (~1 h) | **Studio acceptance on real data:** one task needing a reviewed Python step, e.g. diabetes readmission per distinct patient. Compare the result with an independent calculation. Reopen after reload; interrupt and resume a test run; see a bad result rejected | Recorded per the showcase checklist |
| F8 | Agent | Closeout: `docs/PHASE_3_CLOSEOUT.md` with exit criteria, limits and deferrals; status updates; README rows (per [README_GUIDE](README_GUIDE.md)) | Owner merges → Phase 3 Done |

## 3. Proposed scope cuts (owner confirms)

| Item | Proposal | Why |
|---|---|---|
| P3-8 document corpus | **Move to Phase 4** with the policy-analysis showcase (slice 4.4) that uses it | Not started; it is only needed by PA, and PA is Phase 4 |
| P3-7 mixed typed + Python continuation, Studio multi-step controls | Phase 4 | Python-chain resume, approval pauses and "no write twice" already meet the exit's intent |
| Benchmark group D (documents) | With P3-8 | — |
| MicroVM / gVisor measurement | Phase 7 (server) | Owner chose Docker runc for the laptop |
| Exit criterion 5 (corpus) | Removed from Phase 3 | Follows from the P3-8 move |

With these cuts, Phase 3 needs F1–F8 only. Without them, add P3-8 (fetch worker,
extraction, quote locator), mixed resume, and group D.

## 4. Is the project still worth continuing? (owner question 2026-12-17)

**Short answer: yes, but narrow it. Stop competing on functions; compete on proof.**

- **True:** Codex and Claude Code can already do almost every *function* here: GIS
  conversion, statistics, sandboxed code, approvals, skills, MCP. They do more of it, faster,
  with stronger models. Adding more operations to match them is not worth your time.
- **What they do not give by default** is the product here: an independent check of
  the *data result* (correct CRS, right denominator, the requested layer), approval bound
  to the exact plan, data-class rules for which model may see the data, small-count
  suppression, and a run record that can be reopened and audited. All of this works offline
  on a laptop model, and also when no human is watching (server and scheduled work).
  A user *could* build parts of this around Codex or Claude with hooks and scripts.
  That is exactly the layer this project packages.
- **Unproven:** nobody outside the project has used it yet, and you have not measured
  whether those checks catch errors that Codex or Claude miss.
- **Career value is already real:** governed agent architecture, sandboxing, provenance,
  benchmark method and a full-stack Studio are rare and demonstrable. Keep finishing
  phases to a clean, demoable state rather than expanding scope.

**Recommended direction after Phase 3** (owner decision; not yet made):

1. **Run a small decision test early** instead of waiting for Phase 4. Give the same 10
   real/synthetic data tasks, each with a planted error (wrong CRS, encounter-vs-patient
   denominator, swapped layer, silent row loss in a join), to Claude Code or Codex with
   their GIS/data skills. Record whether each delivers a wrong but confident result. Then
   check those outputs with ActionCharter's checkers. This revises the 2026-12-03
   postponement only if the owner agrees: it is a *check experiment*, not a product comparison.
2. **If the checks catch errors the coding agents miss:** reposition as the *verification
   and governance layer* those agents call. Bring the Phase 6 "checker as MCP tool"
   forward to right after Phase 3. Keep the Personal Studio as the demo.
3. **If they do not:** freeze feature work, polish the README, demo and write-up as a portfolio
   piece, and keep only the server/governance direction if a real user asks for it.
4. Either way, **shrink Phases 4–8 for one person**: single-agent first; multi-agent and
   Kubernetes only with a concrete user or job need.

## 5. Agent instructions

- Save and integrate: *"Read AGENTS.md and PHASE_3_FINISH_PLAN.md. Do F1 and F2 in
  `tmp/p3-recovery/dispatch` on `feat/p3-5-code-dispatch`. Commit locally in logical
  commits (no `.venv`); do not push or merge. Then propose the F3 PR split."*
- After F3 is merged: one agent for F4, one for F5 then F6, each in its own worktree
  **outside `tmp/`** (for example `../ac-p3-4`).
