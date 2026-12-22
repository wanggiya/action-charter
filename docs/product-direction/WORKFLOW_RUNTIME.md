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

The Results view now exposes a saved-run timeline from durable execution and
review records. It shows recorded durations and validation counts, and marks
an advisory timeout independently. Missing fields remain unrecorded. The
timeline renders stage labels and ordinals without source paths, operation
arguments, output values or model text. The GeoPackage browser fixture
reopens the saved record after reload and exercises the timed-out review
display with a substituted review status. Where diagnostics retain a direct
submission-to-run link, opening the timeline reads the linked duration and
reported Planner tokens. Older or independently executed plans may have no
direct link. While a Planner submission is active, the chat subscribes to a
local server-sent event stream (`GET /api/v1/planner/progress/{chat_id}/{submission_id}`)
scoped to the chat and submission IDs. The
server reads saved diagnostics and emits stage codes only. Each connection
ends at a terminal stage or after 60 seconds, with at most four concurrent
streams. The UI falls back to a 2.5-second read-only poll if the stream
disconnects. Durable execution and review use
`GET /api/v1/workflow/progress/{run_id}` to notify Studio that a saved record
changed. Frames carry a fixed status code. Studio reads the existing
governed run view on change, with a polling fallback when disconnected.
The stream neither changes run state nor exposes protected run records.

- P2-O: timeline matches recorded telemetry for a fixture run; no prompt/data content
  in timeline or events (scan test); progress events arrive without polling; UI shows
  progress during a real-model run.
- Phase 3: resume tests for each mismatch case (changed input, changed output, expired
  approval, changed plan) → refused with reason; unchanged case resumes from the right
  step and produces the same verified result as an uninterrupted run.
- Streaming: a test proves partial model output is never executed or saved as a result.

## P3-2 run-workspace storage foundation

The trusted `RunWorkspaceStore` creates a server-generated run under
`<runtime store>/workflow-state/runs/<run_id>`. It publishes one complete
manifest and read-only input snapshots alongside separate process and
outcome directories. A directory lock serializes the per-project run and
snapshot-byte quotas. The manifest verifies a run-bound hash chain and the
declared number of inputs. It is a consistency check in trusted host storage,
whereas authorization and worker isolation are enforced at separate boundaries.

Snapshot staging rejects traversal, symlinks, hardlinks, changed input files
and registered protected CSVs. Workspace publication checks CSV protection again
while holding the registration transaction. A future worker adapter must
recheck policy before exposing a staged file. The store stages declared
individual files, so multipart GIS packages require explicit member binding.

The store has no model-facing or public execution entry point. Worker mounts,
process/output disk limits and verified promotion require the subsequent
runtime and artifact lifecycle. Separate directory paths and file modes
alone provide no cross-worker isolation guarantee.

The trusted runtime can record a rejected step after its worker stops. The
receipt binds the step directory identity and a seven-day default retention
deadline. Explicit cleanup removes only an expired rejected step directory
and retains its receipt, manifest, snapshots and outcomes. Cleanup refuses
a replaced path and is safe to repeat. Automatic invocation and worker-stop
confirmation remain integration work. A runtime retry must never reuse a
rejected step directory.

Before mounting, the worker adapter can prepare a step with only the
normalized inputs declared for it. The store verifies that each snapshot
belongs to the run, still has the recorded SHA-256 and read-only mode, and is
still permitted by protected-source policy. It then creates a fresh private
scratch directory. Existing and previously rejected step IDs cannot be
reallocated. The returned paths are host-side mount candidates. The runtime
adapter still owns the actual mounts, limits, and stop confirmation.
