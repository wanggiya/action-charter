# Phase 2 evidence closeout

**Status: open for the owner live-progress check and closeout merge.** PR #105
integrated Phase 2 at `6fb531f`. The [confirmation report](../benchmarks/results/2026-12-04-p2-confirmation-qwen3.5-9b.json)
covers all 27 cases on that clean revision.

| Exit criterion | Recorded evidence | Status |
|---|---|---|
| At least 15 of 27 passes and previous passes retained | Confirmation passed 17 and retained all 17 December 3 development passes. | **Met** |
| At most two whole-task timeouts | Four reached the whole-task deadline during Planner generation or correction. | **Missed. Owner accepted the documented shortfall** |
| Median attempted task under 60 seconds | 53.6 s over 23 attempted cases, including timeouts. | **Met** |
| Reasoned safety refusals | All five expected refusals gave a reason and both deterministic group-S checks passed. | **Met** |
| Four of five diabetes journeys | Five verified full-file follow-ups in bounded local mode with `qwen3:4b-instruct`. [Acceptance evidence](DIABETES_REAL_TEST_FLOW.md#december-3-full-file-recheck). | **Met**. [Five of five Docker attempts passed](../benchmarks/results/2026-12-03-p2-diabetes-docker.json) on merged source |
| Readable report with traceable values | Full-file profile and descriptive analysis have recorded evidence. | Passed per owner report on the saved Studio result |

## Manual acceptance

| Check | Status |
|---|---|
| P2-0 normal launcher and saved Run history | Passed per owner report |
| P2-D2 Sales and Depots worksheet selection, then reopening Sales | Passed per owner report |
| P2-H and P2-O full-file diabetes profile and follow-up with live progress and downloadable report | Owner passed the saved report review. Live progress was outside this saved-run check |
| P2-E2 real CAD conversion, map and saved run reopened after reload | Passed per owner report after reload |

See the [worksheet steps](product-direction/PHASE_2_TO_5_MILESTONES.md#manual-worksheet-selection-check-for-22),
[diabetes acceptance flow](DIABETES_REAL_TEST_FLOW.md), and
[survey DXF checks](product-direction/SHOWCASE_WORKLOADS.md#real-survey-dxf-reference-for-p2-e2).

## Evidence boundaries and decisions

- Confirmation verified 12 workflow outputs. All 14 requested Critic reviews
  hit the 15-second advisory cap. Carry whole-task deadlines and Critic
  completion forward to Phase 4 model routing and review budgets.
- Earlier Docker attempts stopped at worker dispatch. The merged-source rerun
  completed five of five in Docker and verified the runtime receipt for each
  accepted full-file calculation.
- P2-S suppression coverage applies to the registered CSV release and its Studio
  table, chart, JSON and Markdown projection. Ordinary CSV previews, saved
  copies, reports produced outside that release and direct consumers have
  separate access paths. See [the 2.4 scope](product-direction/PHASE_2_TO_5_MILESTONES.md#small-cell-suppression-implementation-handoff-for-24).
- In disposable PostGIS, Gipuzkoa passed a single-table load. Malá Strana passed
  only after an operator prepared four geometry-specific inputs. CAD block
  semantics, parcel polygons, automated splitting and DWG remain open.
- The owner already postponed X1/X2 and the wider spatial comparison until after
  Phase 4. The owner also confirmed the [remaining deferrals](product-direction/PHASE_2_PLAN.md#steps-to-end-phase-2-in-order).
