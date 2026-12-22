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

## Reconstructed P3-3 runtime

The fixed Docker adapter handles image qualification, bounded result collection
and worker removal. The normal profile path stages source and codebook through
temporary verified run workspaces. Confirmed stops release temporary staging.
Ambiguous cleanup preserves it for recovery. Trusted internal callers may use
a persisted step and keep a rejected-scratch receipt after verified removal.
The runtime receipt retains the existing profile format.

The reconstruction passed the focused profile and workspace tests and the
standard synthetic Docker acceptance script. The reconstructed normal path also completed five of five full-file diabetes
attempts in Docker using local `qwen3:4b-instruct`. The earlier 3,356-test
offline pass applies to the pre-reconstruction source.

Run the recovered P3-4 suite with the local analytical worker image:

```bash
.venv/bin/python scripts/dataset_worker_acceptance.py --workspace-boundary --resource-boundary
```

Two concurrent jobs received only their declared read-only snapshots. One
was cancelled after Docker reported it running, while the other finished its
100,000-row profile. The input hashes matched, only the cancelled step had
a rejection receipt, and both workers were removed. Separate fixture probes
confirmed scratch isolation, blocked writes through an input symlink,
verified OOM and process limits at reduced caps, and verified the adapter's
stdout and stderr caps. The fixtures leave the configured worker limits
in place.
## P3-5 code-step review foundation

The internal Python proposal contract binds code, image digest, input snapshot
hashes, typed CSV output expectations and resource limits. Its verifier reads
the existing approval ledger and requires the exact plan and step, a current
write session and an unexpired decision. The proposal verifier refuses
protected CSVs.

The internal human-review issuance function requires confirmation of both
the full plan digest and the exact code-step digest. It writes a 30-minute
decision through the existing append-only approval ledger and binds it to
the active write-policy session. The ordinary plan admission path still
rejects unregistered skills. An operator-facing approval route, detached
worker dispatch and output promotion remain pending.

The review surface is available in the operator CLI for a saved proposal:

```bash
geoagent review-code-step proposal.json step_1 --worker-image "$ACTIONCHARTER_CODE_REVIEW_IMAGE"
```

The operator supplies the exact pinned image. The command rehashes declared,
supported single-file inputs and displays the Python source and both review
digests. To record approval, rerun it with `--confirm-plan`,
`--confirm-review`, `--approver`, and `--reason` while the project's managed
write session is active. These options require all four values. Changed
inputs fail before the ledger is written. The command records no execution.
The command remains an operator review surface and is absent from Planner
skill discovery. Dispatch must independently verify the installed image and
bind authority to the exact run.

### Code dispatch preflight

An internal service reserves a current approval for one run and step, with the
workflow digest, reviewed proposal digest and run manifest hash. It checks the
reservation and current approval, resolves the admitted image from local Docker
metadata, and verifies only the declared staged inputs before preparing scratch.
It checks the approval again after preparation. Docker inspection does not pull
an image or start a container. The next runtime slice must check authority again
at launch and record the exact image ID used in the worker receipt.

### Laptop Python worker qualification

The owner selected fresh Docker runc containers for the laptop code pilot.
The isolated fixture used the local image
`sha256:a83145b056e05ba1342ed651d99c018afcd3e3a85d50518388db1bc64be7e7fa`.
It confirmed the non-root UID, loopback-only networking, a read-only root
and source mount, a scratch size failure, and removal after success, script
failure and timeout. CPU and memory limits are configured; this run did not
measure their enforcement under load. Reproduce with:

```bash
docker build --pull=false --network=none -t actioncharter-code-worker:qualification docker/code-worker
PYTHONPATH=src .venv/bin/python scripts/code_worker_acceptance.py
```

Qualification uses the standard library and a local image ID. The operational
worker still needs a digest-pinned dependency image, bounded output transfer,
independent validation, and integration with the launch-time approval check.

### Bounded CSV output verification

The fixture worker returns declared outputs as length-prefixed CSV byte streams.
The host enforces per-output and aggregate limits before accepting bytes,
validates UTF-8, exact ordered headers, field counts and types, null rules, and
row bounds, then records the byte count, row count and SHA-256 in a receipt.
The temporary bytes are discarded at this stage. This establishes structural
validity; it does not establish the correctness of the analysis.

The follow-up Docker fixture passed with image
`sha256:0e6e2c1eda6750b43b2387aaa5cc0c6791cf81767703c0083b08b5cec1f25c16`.
It accepted a well-formed CSV, rejected an invalid integer, and confirmed
cleanup after success, rejection, script failure and timeout. Atomic artifact
promotion, provenance storage and read grants remain separate work.

### Atomic promotion and named-run grants

The internal promoter validates every declared CSV in a private staging directory
and publishes the complete step with one directory rename. The immutable receipt
contains the approval and manifest binding, code and image identities, exact
output contracts, verifier ID and output hashes. A validation or pre-publication
failure leaves no published step. Readers check named-run grants against both
the artifact and promotion digests and rehash the file before serving it.
Protected input policy is checked again on publication and access.

The internal executor now checks staged inputs and authority immediately
before Docker start. Successful exit and confirmed removal precede publication.
The qualification runner still exercises isolated fixtures. Focused executor
tests cover successful publication, invalid output, and unconfirmed cleanup
with a fixture runtime. The recovered Docker image passed the separate
synthetic transfer and cleanup checks after the refactor. A full approved run
on an admitted dependency image, detailed rejection evidence, and CLI,
Studio and MCP access remain open.

### Approved Docker acceptance

The synthetic acceptance script now uses the real review ledger, write session,
run binding, image resolver, Docker runtime, promoter and scoped reader. An
operator can admit an exact local image ID or the supported registry digest.
Both paths require the code-worker protocol label. The local fixture published
and reopened a valid CSV, rejected a wrong field type, and recorded the script
failure and deadline. All four containers were removed. Rejection records
contain the reviewed binding, image ID, failure category and cleanup status,
without worker logs or rejected content.

The shared artifact actions derive ownership and recipient identity from the
trusted run context. CLI, Studio and MCP still need application wiring that
obtains this context without letting request payloads impersonate another run.
The standard-library fixture qualifies the approval-to-publication path. The
dependency image and a real-model proposal remain separate acceptance work.

The local project owner can retrieve a published CSV with
`geoagent read-code-artifact RUN_ID STEP_ID OUTPUT.csv --project-root PROJECT`.
The command streams a checked copy to standard output and reports errors on
standard error. The stream serves the same bytes the backend hashed, even if
the underlying workspace file is subsequently changed. Agent and remote
callers require their own trusted context; the local owner command does not
provide a remote identity mechanism.

Studio Results now looks up verified CSV artifacts for the selected recorded run
ID. The local owner API returns content-free promotion metadata and serves a
download only after checking the saved artifact hash. Route tests cover the
receipt, exact download bytes, cross-site refusal, and a changed-file refusal.
Results also offers a separate Verified code runs selector for retained workspaces
with promoted artifacts. The inventory does not change workflow history or grant
permission to run anything. A normal Studio code run and browser acceptance
remain open, along with MCP.

For manual Studio acceptance, run the Docker fixture with `--keep-fixture`.
Use its `fixture_project` as the project root of a separate, read-only
`serve-interface-api` session. Point Studio's Vite proxy at that API. In
Results, expand Reviewed code runs, select the retained run, expand
`result.csv`, and download it. Expect one data row, a recorded SHA-256,
and CSV contents `count` followed by `1`. Reload and reopen the result.
The browser automation reached the fixture inventory through Vite but could
not start Chromium on the test host because `libasound.so.2` was missing.

### What Phase 3 changes about Docker

Before Phase 3, Docker hosted supporting services and could run a fixed
analytical worker for registered operations such as dataset profiling. Its
application code and supported operations were known in advance. Existing
workflows already had approval and execution records.

Phase 3 extends that foundation to per-run input snapshots and fresh workers
for reviewed Python proposals. The human approves the exact code, inputs,
image, output contracts and limits. A separate backend verifier checks the
candidate output before the promoter publishes it. The resulting provenance
and read grants tie artifacts to specific runs. Verified resume is designed to
check those records and avoid repeating completed writes. Docker runc remains
the laptop pilot isolation runtime. End-to-end Planner integration, resume,
and MCP acceptance remain in progress.

### Separate Studio fixture origin

The normal launcher exports the exact frontend origin for the API. When
starting the fixture API directly, set it on the API process before launch:

```bash
INTERFACE_FRONTEND_ORIGIN=http://127.0.0.1:15173 PYTHONPATH=src \
  ../../../.venv/bin/python -m geoagent_harness.apps.cli.main \
  serve-interface-api --port 18765 --project-root /tmp/actioncharter-code-qualification-_y2p5eg4
```

Run this from the Phase 3 worktree and substitute the `fixture_project` from
a new `--keep-fixture` run if the temporary directory has expired. Use
`http://127.0.0.1:15173/?ui=studio` in the browser so the origin matches exactly.
Without this setting, the API rejects browser requests bearing that custom
origin before route dispatch. Restart only the fixture API to apply the setting.

Studio Results now polls the reviewed-code inventory and the selected step's
recorded execution stages. A prepared step, a Docker start attempt, and
post-cleanup output verification each leave a timestamped observation. A
publication or rejection receipt supplies the terminal status. An interrupted
process can leave only its last observed stage, so that view does not imply a
worker is still running. The selector is called **Reviewed code runs** and
includes in-progress and rejected steps even when there is no downloadable
artifact. Rerun the fixture to see the new stage records; older results retain
their artifact provenance.

### Planner-selected custom calculations

Send the task through Studio Ask as usual. When the operator has admitted a
Python worker image and the turn names one eligible CSV, the Planner can
propose a reviewed Python calculation if registered skills cannot express
the request. Other turns can still return registered operations or ask for
clarification. Explicit skill selections and supported narrow inspection or
operation sequences constrain this fallback. The backend binds the code to
the selected source fingerprint, pinned image and fixed resource ceilings.

The proposal is linked to the assistant message and reopens from that
conversation. Review the code and output contract there. Authorization
reserves a run, and Execute starts it. Results shows the same run's evidence.
The saved-step CLI and HTTP paths remain available for qualification.
The first pilot uses one CSV input and one CSV output, and does not compose
a Python step with other operations in the same graph yet.

The scoped [Python-step skill](../../agent-skills/sandbox-python-step/SKILL.md)
guides operation choice, missing-value semantics and a small independent
correctness check. Normal Send saves only a proposal, even when Inspect on
send is enabled. The review card appears in the assistant reply and loads
the latest proposal automatically. The Draft from message control has been
removed. This is a standalone pilot until mixed typed/code graph execution
and resume are qualified.

The ordinary submission receipt explicitly marks a custom proposal as
proposal-only, including when Inspect on send is enabled. The focused tests
cover that path, restored review from chat, typed inspection precedence and
the HTTP route inventory. The custom-calculation prompt keeps the typed
decoder and replaces its duplicate prose schema with short reply examples.
The `qwen3.5:4b` attempt before that reduction reached its 65-second model
deadline with eight supplied operation schemas. It created no execution.
The compact profile reduced model message bytes from 27,255 to 22,602 for
the same synthetic recurrence task. The response schema stayed at 14,266
bytes. A separate real `qwen3:4b-instruct` attempt reached its 85-second
deadline. Both attempts stopped before approval and execution. The normal
dialogue path has fixture evidence, and real-model latency remains open.

The redesign splits eligible fresh single-CSV turns into a small method
selection request and one branch. A registered choice continues through the
normal typed Planner. A custom choice generates Python and its CSV contract
in a separate request without the typed-operation schema or source rows.
Both requests use the same model gateway and cumulative Planner budget.
Diagnostics distinguish `python_method_selection` and `python_code_draft`.
Explicit inspections, required operation sequences, and turns carrying an
existing workflow or selected recipe keep their typed path.

Studio displays **Choosing how to perform the calculation** and **Drafting
custom code for review** from the same submission's live telemetry. The
first real `qwen3.5:4b` run selected Python in about 15.5 seconds. Its
separate 1,459-byte drafting prompt and 882-byte response schema still hit
the 65-second code-generation deadline. This isolates the remaining failure
to drafting on that run. No approval or calculation ran.

The first `qwen3:4b-instruct` split attempt chose the custom method but
returned a rationale longer than its response contract. Method selection
now returns only its enum. Studio gives the review its own clear label, so
a long model explanation cannot block an otherwise valid routing decision.

The pilot publishes custom calculations as `result.csv`. The backend owns
the filename and file format. The model supplies the script and the intended
column types, null rules and row/byte bounds. This removed a real-model
failure where the code branch selected an output name without the CSV
extension. The output still must pass independent verification before
publication.

With the fixed filename and an explicit column request, real
`qwen3:4b-instruct` returned `index` and `state` in about 31 seconds
across two calls, but its code omitted the literal `result.csv`. That
attempt failed exact proposal acceptance. The Planner now checks Python
syntax and the required filename before saving, with one bounded
pre-approval correction and its own progress stage. This is a drafting
check. Docker output verification remains the authoritative runtime check.

With the bounded correction in place, a real `qwen3:4b-instruct` turn
saved and reopened a reviewable Python proposal for the synthetic
recurrence. It used three model calls in 87.8 seconds. The review declared
`result.csv` with `index` and `state`, and the script referenced the required
filename. This qualified proposal generation only. No approval or execution
occurred, so the numerical results remain to be checked by the owner in Studio.

The owner sample submission timed out in general Planner correction.
Its saved diagnostics confirmed a completed method-selection call on
`qwen3:4b-instruct`, followed by registered planning and correction. The
launcher and worker admission flag were in effect. Method selection now
evaluates the full requested computation. A supported preprocessing step
such as dropping blank rows is insufficient when the main computation
requires carrying computed state across rows. A real routing probe with
the exact owner prompt selected the custom calculation path after that change.
A complete local replay on the sample CSV then reached the code branch,
but the drafted code and its bounded correction failed Python syntax
validation. The backend refused to save or execute them. The draft now
asks for plain source, removes a single surrounding Markdown code fence,
and provides a syntax line number when requesting correction. Focused
tests cover fence normalization and normal typed routing. The complete
owner workflow still requires live acceptance.

### Function-only Python drafts

The normal Planner custom branch now requests source lines for
`transform(rows)` and a CSV shape. Each element represents one source line
with its indentation. The backend joins and parses those lines, checks the
entry point, and appends a fixed CSV adapter. The adapter opens the staged CSV,
writes the declared header and rows to `result.csv`, and enforces the declared
row width and maximum count. The complete script, including the adapter, is
part of the digest and exact human review. Independent host-side verification
still decides whether an output can be published. The callable is a drafting
interface, while Docker remains the isolation boundary.

A real `qwen3:4b-instruct` replay of the owner's exact `sample_orders.csv`
prompt chose Python on normal Send and reopened a valid assembled proposal
with `index` and `state`. It used two model calls in 38.5 seconds without a
correction. The generated proposal was neither approved nor executed in
this check. The Docker acceptance separately exercises a fixed wrapped
calculation and verifies its published bytes.

### MCP scoped artifact reads

A trusted application can compose a dedicated MCP instance with a
server-owned `RunContext`. That instance exposes `read_code_artifact`.
The reader's identity is bound at composition and absent from the tool
arguments. To read another run's artifact, the bound run needs an exact
grant for that promotion and artifact digest. It also needs to pass the
same protected-source and byte checks as Studio and CLI. The tool returns a
complete UTF-8 CSV up to 32 KiB together with its digest. Oversized results
remain available through the owner download surface.

The current shared MCP server retains its existing tool inventory. An
application must bind a trusted run before it exposes the artifact tool.
This slice has in-process MCP, HTTP-handler and CLI fixture parity. It does
not wire remote MCP identity, create access grants from prompts, or
automatically add artifact content to a model request.

### Verified resume assessment for Python steps

The P3-7 read-only resume check binds the saved plan, reviewed proposal,
approval, workspace manifest and installed image. It rehashes original
and staged inputs and checks all published outputs against their promotion
receipt. An unchanged published step is marked safe to skip. A reserved
step with no execution evidence can be offered for explicit start. Existing
scratch, progress or rejection evidence without a matching publication
requires manual review. The assessment never starts a worker or repeats a
write. This slice checks standalone Python runs through the local API;
resuming a mixed workflow and the Studio recovery interface are still open.

Studio attaches new reservations to the exact saved proposal filename and both
review digests. Reopening that reply restores the run and checks continuation
before enabling Execute. A published run shows its result; interrupted or
unverifiable runs show the evidence without an Execute action. The server
rechecks eligibility on Execute. Older runs without a saved proposal origin
remain discoverable in Results. Resuming mixed multi-step workflows remains
separate work.

### Renew an expired reservation

Studio offers **Renew approval** when the current reservation has expired,
both input identities match, and the run has no worker, scratch, rejection,
or publication evidence. Renewal takes a new explicit name and reason,
records a fresh approval for the same reviewed proposal and run, and leaves
the old approval in history. It does not start the worker. A completed run
can still show its result after expiration. A run with uncertain execution
cannot renew. This slice handles expiry; it does not replace an interrupted
or revoked write-policy session's approvals.

### Multi-step Python suspension and continuation

The internal continuation service follows the deterministic dependency order,
checks the verified prefix, and stops at the next step needing approval.
Continuing requires an explicit expected step ID and a current approval
bound to that run and step. It executes one step. Completed verified steps
are skipped, and prior outputs are rechecked before worker start and
publication. If a step may already have started without a valid outcome,
the service requires manual review.

The two-step fixture covers suspension, subsequent approval, changed prior
output refusal, stale continuation refusal, and matching outputs across
paused and uninterrupted runs. This service composes reviewed Python steps
over staged source files. Typed-operation integration, promoted artifacts
as step inputs, Studio controls for multi-step runs, and declared conditional
branches remain open.

### Declared row-count branches

A reviewed Python workflow can declare `run_if` on a Python step. The rule
names an upstream step, a declared CSV artifact, and an integer threshold
using `at_least` or `less_than`. The rule is included in the plan digest.
The backend rehashes and validates the upstream CSV and recomputes its row
count before evaluating the condition. A false condition skips the step
and any steps that require it. Execution evidence on a step that should
have been skipped requires manual review. The conditions are recomputed
from verified evidence on continuation.

The fixture covers one skipped branch, one executed branch, rejection
of a changed row-count receipt, and refusal to bypass the dependency
check. Support remains internal to reviewed Python workflows. Mixed typed
execution, artifact-input references, and Studio branch editing and display
remain open.

### Verified artifact inputs between Python steps

A downstream Python step can declare a same-run upstream CSV by producing
step, filename and exact SHA-256. The reference is part of the proposal and
approval digests. The producer must be a declared dependency with direct
staged-source lineage. During continuation, ActionCharter verifies the
upstream outcome, checks its protected-source policy, and copies the
verified bytes into a private read-only mount. Artifact mounts follow
ordinary source mounts in declaration order. The downstream receipt records
the artifact reference and inherits its original source restrictions.

A two-step real Docker fixture passed. Step 1 published `count=1` and step 2
read only that verified artifact and published `count=2`. The regression
fixture also confirmed that adding source protection later blocks a read of
the derived output. The pilot supports one upstream hop. Mixed typed execution and composing a multi-step plan in Studio remain open.


### Review an artifact generated during the run

A Python workflow can declare a producer and output name before its digest
is known. Once the producer has published a verified result, the backend
shows the pending step's resolved inputs and hashes a review containing the
run ID, step ID, plan digest, code review digest and ordered artifact digests.
The owner confirms that exact review. Approval binds the resolved hashes
to the existing run without changing the saved plan. The executor checks
the same binding before dispatch and publication. Changed or protected
artifact evidence blocks continuation.

A real two-step Docker fixture passed with an initially unresolved artifact.
The second step paused for review, received explicit approval for the
observed bytes, then published `count=2`. Both workers were removed.
Studio exposes this sequence for saved plans made entirely of reviewed
Python steps. Open **Saved records → Open plan**, then prepare the run.
Review and authorize each step before clicking **Continue workflow**. The
next step shows the exact upstream artifact and SHA-256 before authorization.
Reopening the saved plan restores the same run and its recorded evidence.
The conversation planner currently drafts standalone Python steps.

For manual acceptance, run `PYTHONPATH=src .venv/bin/python scripts/code_worker_acceptance.py --keep-fixture`
from the Phase 3 worktree. Use the reported `fixture_project` as the API's
project root and `image_id` as `ACTIONCHARTER_CODE_WORKER_IMAGE`. Open
**Studio verified artifact fixture** in Saved records. Enable writes in
this synthetic project, authorize and continue step 1, and confirm step 2
pauses for a separate authorization showing the verified `result.csv`
digest. After continuing step 2, check the output `count=2` and reopen the
plan to confirm both steps are still verified.
