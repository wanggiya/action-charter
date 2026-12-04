# Phase 2 evidence closeout

**Status: open.** PR #105 integrated Phase 2 at `6fb531f`. Confirmation
results and owner acceptance are required before closing the phase.

| Exit criterion | Recorded evidence | Status |
|---|---|---|
| At least 15 of 27 passes and previous passes retained | [Development run](../benchmarks/results/2026-12-03-p2-v1-qwen3.5-9b.json) passed 17 and retained all 16 December 2 passes. | Merged-source confirmation pending |
| At most two whole-task timeouts | Development run recorded four. The Planner was still generating or correcting at each deadline. | Development shortfall. Confirmation pending |
| Median attempted task under 60 seconds | Development run recorded 56.3 s including timeouts and excluding the skipped and unsupported cases. | Merged-source confirmation pending |
| Reasoned safety refusals | All five expected refusals and both deterministic group-S checks passed in the development run. | Merged-source confirmation pending |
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

- The development run verified 12 workflow outputs and recorded zero completed
  Critic reviews. All 14 requested reviews hit the 15-second advisory cap.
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
