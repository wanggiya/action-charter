# 2026-12-03 — Postpone the Claude/Codex comparison until agent modes are ready

## Context

The 2026-11-23 [platform direction](2026-11-23-platform-direction.md) placed X1
(Claude/OpenAI API provider profiles) and X2 (external coding agents scored by our
checkers) before Phase 3, and suggested them as material for the second public post.
The first post was published on 2026-11-29 without them. Phase 2 is in closeout.
Comparing ActionCharter with Claude Code or Codex before it has single-agent and
multi-agent modes (Phase 4) compares an incomplete agent with complete ones.

## Decision (owner)

- The Claude/Codex comparison (**X1, X2**, the 40-task spatial comparison and its
  write-up, P2-GIS wider comparison) is **postponed until agent modes are ready**:
  planned after the Phase 4 exit, alongside Phase 6 interop where useful.
- It is no longer Phase 2 work and no longer a Phase 3 entry condition.
- Post #2 uses Phase 2 results instead (benchmark before/after, diabetes journey,
  CAD import).
- Vultr V1–V3 stay optional experiments, not gates.

## Consequences

- [PHASE_2_PLAN.md](../product-direction/PHASE_2_PLAN.md#closeout-plan-2026-12-03--read-first),
  [WORKING_METHOD.md](../product-direction/WORKING_METHOD.md),
  [PLATFORM_DIRECTION.md](../product-direction/PLATFORM_DIRECTION.md),
  [GIS_BENCHMARK_PLAN.md](../product-direction/GIS_BENCHMARK_PLAN.md) and
  [PHASE_2_TO_5_MILESTONES.md](../product-direction/PHASE_2_TO_5_MILESTONES.md) are updated.
- The existing X2 scorers and isolated layout (fixture-verified 2026-11-23) are kept
  unchanged for later use.
- Data rules for the later comparison are unchanged: synthetic or public data only,
  one vendor at a time, spending cap set by the owner before any run.
