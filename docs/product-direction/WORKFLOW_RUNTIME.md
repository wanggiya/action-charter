# Workflow runtime abilities — graph, resume, streaming, observation

Recorded 2026-11-21 from an owner discussion. **Direction; partly implemented.**
Common agent-framework abilities (workflow graphs, suspend/resume, streaming,
tracing) are widely described in agent-engineering literature. ActionCharter builds
them **so that they preserve proof**: the graph is the authorization, resume is
verified, streaming is display only, traces are content-free by default.

## Current state (2026-11-21)

| Ability | Exists | Missing |
|---|---|---|
| Workflow graph | Typed step graph (`depends_on`, `contracts/graph.py`), Graph workspace, Snakemake export; approval bound to the exact plan digest | Live run status on the graph; declared branches/conditions |
| Resume | Durable workflow state with transitions; read-only assessment `resume_allowed` / `manual_review_required` / `terminal` (`core/ledger/workflow_state/resume.py`); chat/workflow restoration after refresh | Continuing a run from the last verified step; suspend for approval mid-run and continue |
| Streaming | — (model calls use `"stream": False`; the interface polls run progress) | Progress events; text streaming for reports/chat |
| Observation | Evidence ledger, Critic review, content-free model telemetry, benchmark | Per-run timeline of planning, model calls (time/tokens), steps, verification, Critic; optional standard export |

## Our version

| Ability | Rule |
|---|---|
| **Graph = authorization** | The model proposes the graph; policy validates it; the human approves that exact graph (digest). Branches only on **declared, deterministic conditions** recorded in the plan. A model may not change the graph during a run without a new approval |
| **Verified resume** | Before continuing: input hashes unchanged, completed step outputs unchanged (snapshot hashes), approval valid and matching the plan digest, policy and budgets still allow it. Any mismatch → stop and ask; never guess. Resume starts from the last **verified** step |
| **Streaming is display only** | Progress events (step started/finished/verified/failed, Critic reviewing) and streamed text are shown to the user; nothing is executed or recorded as a result until the complete output is validated |
| **Content-free observation** | Run timeline built from existing telemetry: durations, token counts, call counts, statuses — no data values or prompts by default. Export (e.g. OpenTelemetry) is opt-in and follows the same data-egress classes as model calls |

## When

| Phase | Work |
|---|---|
| Before the first post | Nothing new (demo freeze). Public wording limited to what exists: every run is a recorded, approved graph with evidence |
| **Phase 2 (P2-O)** | Run timeline + live progress events replacing polling. Needed to reach the Phase 2 time/timeout targets and to show progress during slow local-model calls |
| **Phase 3** | Verified resume from the last verified step (uses run-workspace snapshots); suspend for approval mid-run and continue; live status on the graph; declared branches |
| **Phase 5** | Streamed text in reports/chat; polished graph view |
| **Phase 7** | Resume after server restart via the job queue; optional OpenTelemetry export to an organisation's monitoring |

## Verification

- P2-O: timeline matches recorded telemetry for a fixture run; no prompt/data content
  in timeline or events (scan test); progress events arrive without polling; UI shows
  progress during a real-model run.
- Phase 3: resume tests for each mismatch case (changed input, changed output, expired
  approval, changed plan) → refused with reason; unchanged case resumes from the right
  step and produces the same verified result as an uninterrupted run.
- Streaming: a test proves partial model output is never executed or saved as a result.
