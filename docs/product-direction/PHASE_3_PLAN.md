# Phase 3 — isolated, recoverable run workspaces

Planned 2026-12-04. **In progress in the Phase 3 worktree.** Entry gate: the Phase 2 closeout is merged and
`main` is clean ([remaining Phase 2 steps](PHASE_2_PLAN.md#update-2026-12-04--what-is-left-read-this-first)).
This plan extends the phase table in [WORKING_METHOD.md](WORKING_METHOD.md) and the
milestones 3.1–3.5 in [PHASE_2_TO_5_MILESTONES.md](PHASE_2_TO_5_MILESTONES.md#phase-3--isolated-recoverable-run-workspaces).
It incorporates the agent draft `tmp/p2-closeout/final-WB5eDP/PHASE_3_PLAN.draft.md`.
Background: [workflow runtime](WORKFLOW_RUNTIME.md), [platform direction §3 workers](PLATFORM_DIRECTION.md#3-workers-one-control-layer-several-kinds-of-worker),
[server autonomy](SERVER_AUTONOMY_DESIGN.md).

The owner approved engineering closeout with outstanding release
qualification carried forward. See the [Phase 3 closeout](../PHASE_3_CLOSEOUT.md)
for gate status and the release work that remains.

## Approved Phase 3 scope

The owner approved moving the governed document corpus and mixed
registered-operation/Python resume to Phase 4. Document benchmark group D
moves with the corpus. Phase 3 retains Python-only resume and Studio
artifact evidence. The Phase 3 benchmarks cover v1 and groups C, B and R.

## Current delivery order

1. Verify saved-plan opening through Studio, its proxy and the API on the
   same project. A synthetic two-step plan opened through Vite and the real
   ActionCharter HTTP API without creating a run. The upstream-unavailable
   case returned a JSON HTTP 502. A private Chromium session opened the same
   type of saved plan through Vite and displayed **Prepare workflow run**.
   The cause of the original session failure remains unverified.
2. Start a fresh Studio conversation on real data. The Planner discovers
   fields, uses registered operations and proposes Python when needed.
   Acceptance requires a readable analysis report with recorded evidence.
3. Interrupt that analysis after a verified intermediate result and resume
   it. Compare outputs to the uninterrupted run, verify writes occur once,
   and confirm that Studio and CLI report the same evidence.
4. Close against the exit criteria below on one release candidate. Distinguish
   implemented features, verified behavior and open gates. Phase 4 compares
   agent modes on the shared runtime. Phase 5 delivers Guided and Studio
   interfaces with a Linux Personal package.

## 1. Goal

Every run gets its own **workspace**: read-only input snapshots, a private
**process area** where work happens, and an **outcome area** that receives only
**verified** results. On top of this, the model may propose **its own code** (the
main breadth strategy), a stopped run can **resume from its last verified step**, and
the policy-analysis workload will get a **governed document corpus** in Phase 4.

Core principle unchanged: the model proposes (plans, code, branches); deterministic
software authorizes, runs in the sandbox, verifies, promotes and records evidence.
Model-written code is untrusted; **the sandbox contains it and verification decides
whether its output counts**.

## 2. What already exists (reuse, do not rebuild)

| Piece | Where | Phase 3 use |
|---|---|---|
| Fixed Docker worker: fresh container per job, `--network none`, read-only root, non-root, cap-drop ALL, memory/pids/CPU limits, tmpfs scratch, input snapshots with hashes, generated job names, verified cleanup | `workspaces/sandbox/manager.py` (`run_profile`, `launch_command`, `snapshot`) | First client of the generic sandbox runtime (P3-3); its limits are the baseline |
| Local bounded workers with rlimits | `workspaces/sandbox/inspection_worker.py`, `capabilities/worker.py` | Keep for typed operations; not for model code |
| Content-addressed immutable artifact store with quota and owner scope | `workspaces/sandbox/manager.py` (`record_artifact`) | Pattern for the outcome area |
| Durable workflow state + transitions; read-only resume assessment (`resume_allowed` / `manual_review_required` / `terminal`, `automatic_execution_allowed: False`) | `core/ledger/workflow_state/` | Base for verified resume (P3-7) |
| Plan digest bound to approval; typed step graph (`depends_on`) | `contracts/graph.py`, approvals | Code and branches become part of the approved digest |
| Run timeline + progress streams (P2-O) | `apps/http/progress.py`, Studio `RunTimeline` | Live graph status (P3-7) |
| Protected-source path bindings (P2-S) | `platform/storage/protected_sources.py` | Sandbox staging must refuse protected inputs (P3-2) |
| Append-only ledger contracts, local adapters | `platform/storage/ledger_*.py` | Promotion and grant records (P3-6) |
| Workspace layout (`output_root`, runtime store) | `platform/layout.py`, `platform/workspace.py` | Location of run workspaces |
| Benchmark runner, disposable DB fixtures, real-model evidence labels | `apps/benchmark/` | Suite v2 groups (P3-10) |

Not present: generic run workspace, model-written code execution, promotion
records, scoped read grants, resume that actually continues, approval suspension,
declared branches, web fetch, PDF/HTML extraction.

Host facts (2026-12-04, owner laptop): WSL2, `/dev/kvm` present, 16 vCPU,
**about 7.6 GB RAM visible to WSL (about 3 GB free while the app and model run)**,
Docker 29.7.2. Memory is the binding constraint.

## 3. Design

### 3.1 Run workspace layout

```
<runtime store>/runs/<run_id>/
  manifest.json      # RunManifest (append-only events, hash-chained)
  inputs/            # read-only snapshots (0444), sha256 recorded
  process/<step_id>/ # private scratch + candidate outputs; writable only by that step's sandbox
  outcomes/          # promoted, content-addressed, immutable; written only by the promoter
```

- `run_id` is generated by the platform (unguessable); agents never choose paths.
- Inputs are snapshotted once per run; every step mounts only the inputs it declares.
- Retention: manifests and outcomes kept; rejected process files deleted after a
  configurable period (default 7 days, owner decision D6); quota per project.
- New L0 contract `contracts/run_workspace.py`: `RunManifest`, `InputSnapshot`,
  `StepRecord`, `ArtifactRecord` (`candidate` → `verified` → `promoted` | `rejected`),
  `PromotionRecord`, `ReadGrant`, `OutputContract`, `CodeStep`, `ResumeCheck`.
  Run `scripts/check_import_layers.py --strict` to place the services (expected:
  contract L0, store/runtime in the existing platform/workspaces layer, actions in
  `task_actions`, adapters in `apps`).

### 3.2 Sandbox runtime adapter

One interface, several implementations, chosen by configuration:

```
SandboxRuntime.prepare(manifest, step) -> job
SandboxRuntime.run(job, payload, limits, deadline) -> result + runtime receipt
SandboxRuntime.cleanup(job)  (always; verified)
```

| Implementation | Isolation | Where | Status |
|---|---|---|---|
| `docker-runc` | Containers (shared kernel) | Laptop default today | Exists for the profile worker |
| `docker-gvisor` (`runsc`) | User-space kernel; no KVM needed | Laptop hardening option | Measure in P3-1 |
| `microvm` (Firecracker or Kata) | VM per job (KVM) | Linux servers; WSL2 with `/dev/kvm`; optional Vultr | Measure in P3-1; Platform target |

Laptop note (owner question 2026-12-04): **the laptop default does not need KVM.**
Containers (`docker-runc`, `docker-gvisor`) run inside the existing WSL2 VM and share
its memory; KVM in WSL only matters for the optional microVM measurement. A sandbox
on the Windows side was considered and rejected: WSL2 is already one Hyper-V VM
(capped at 8 GB by `.wslconfig` on a 15.6 GB host), so a separate Hyper-V VM would
reserve its own RAM and kernel (more memory, not less); Windows Sandbox runs Windows,
not the Linux worker image; crossing the Windows↔WSL file boundary is slow and weakens
the path/hash checks; and the Personal package (Phase 5) and Platform servers are
Linux. If memory is short, raise `memory=` in `.wslconfig` (e.g. 10 GB) rather than
adding a VM.

Rules for every runtime: fresh sandbox per job by default; no network unless the
step is a governed fetch (3.6); only broker-issued credentials (none in Phase 3);
image pinned by digest, recorded in the receipt and part of the approval; limits
always explicit; partial output never published; cleanup verified or the run stops.

### 3.3 Code step (model-written code)

A new step kind in the plan:

```yaml
kind: code
language: python            # Phase 3: Python only (decision D2)
image: actioncharter-code-worker@sha256:...   # pinned libraries; no pip at run time
code_sha256: ...            # code text shown to the human and bound to the plan digest
inputs:  [ {ref: input:diabetic_data.csv} ]
outputs: [ {name: readmission_by_age.csv, contract: tabular, schema: {...}, rows: {min: 1}} ]
limits:  {cpu_seconds: 120, memory_mb: 1024, scratch_mb: 256, wall_seconds: 180}
```

- Planner proposes the code (guided by an agent skill `agent-skills/sandbox-python-step/`,
  skills before code). Policy checks deterministically: declared inputs exist and are
  in scope (protected sources refused), outputs only under the step's process area,
  size and limit caps, image allowed. Static lint is advice only; security comes from
  the sandbox.
- The human approves the exact digest (code + image + inputs + outputs + limits). Any
  change, including a model "fix", needs a new approval: in Phase 3 every correction
  is a new proposal, with no automatic correction loop (owner decision D7).
- Image `actioncharter-code-worker`: Python, pandas, numpy, scipy, statsmodels,
  geopandas, shapely, pyproj, GDAL CLI; non-root; no network.

### 3.4 Verify and promote

- Each declared output has an `OutputContract`: tabular (schema, types, row range,
  null rules), vector (CRS, geometry validity, type, extent within input extent),
  raster (CRS, size, NoData), report (required sections, every number linked).
- Verifiers are deterministic and independent of the code that produced the output;
  reuse existing checks (GIS checker, validation checks). Where a typed operation can
  recompute a value, cross-check it.
- Only the promoter writes `outcomes/`; it records a `PromotionRecord` (artifact sha256,
  contract, verifier ids and results, image digest, code sha256) in the append-only
  ledger. Failed outputs stay `rejected` in the process area; the model sees a failure
  summary only, never the raw rejected file.
- Critic review stays advisory and separate (its timeouts are a Phase 4 item).

### 3.5 Scoped reads

- Other runs, agents and the model context read **only promoted outcomes**, only via a
  `ReadGrant` (artifact sha256 + scope: owning conversation, named run, or project),
  checked in one place used by CLI, HTTP and MCP.
- No access by guessed IDs; protected-source rules (P2-S) apply to promoted artifacts
  derived from protected inputs (grant refused unless released).

### 3.6 Verified resume, suspension and branches

- **Resume** from the last verified step. Before continuing, `ResumeCheck` requires:
  input hashes unchanged; completed step outputs unchanged (promoted hashes); approval
  valid and matching the plan digest; image digests unchanged; policy and budgets still
  allow it. Any mismatch → refused with the reason; nothing guessed.
- **Writes happen once.** Each write step records a write receipt (target identity,
  idempotency key = hash(plan digest, step id, input hashes)). A write that started
  without a verified receipt → `manual_review_required` (existing rule), never repeated
  automatically.
- **Suspend at an approval boundary.** A plan may declare `approval_before: step_x`.
  The run stops in `awaiting_approval`; continuing requires an approval bound to the
  same plan digest and the recorded outputs so far.
- **Declared branches** only on deterministic predicates over verified outputs (a check
  passed/failed, a count above a threshold), written in the plan and in its digest. No
  model decisions during the run.
- **Live graph status** reuses the P2-O progress stream; per-step status on the Graph.

### 3.7 Document corpus (policy analysis PA3)

- **Fetch worker** in its own sandbox; network only through an egress proxy that allows
  owner-approved domains (decision D3); HTML and PDF only; size cap (20 MB); no cookies
  or scripts; robots.txt respected. Records URL, final URL, time, status, sha256.
- **Extraction** in a network-none sandbox: HTML → text with character offsets; PDF →
  text with page numbers (pinned library). Stored as corpus artifacts with provenance.
- **Quote locator**: given a quote, return document, page and offset, or "not found".
- Fetched text is public, **untrusted data**: never instructions (prompt-injection test).

### 3.8 Studio and CLI (minimal; polish is Phase 5)

- Studio Results → **Run workspace** panel: inputs, steps, candidate/rejected/promoted
  outputs with verifier results, approval boundary with **Continue**, resume refusal
  reasons.
- CLI: `geoagent run-workspace show RUN_ID`, `geoagent run resume RUN_ID`
  (assessment only by default; `--continue` after checks pass). Same task actions as Studio.

### 3.9 Vultr KVM test host (optional, for P3-1)

The laptop already exposes `/dev/kvm` in WSL2, so P3-1 can start locally. Vultr adds a
**plain Linux server** measurement (the Platform path) without WSL in the way.
Bandwidth (owner has 2 TB) is not the limit; credit and KVM support are.

1. Create the smallest cloud compute instance first and check KVM:
   `grep -cE 'vmx|svm' /proc/cpuinfo; ls -l /dev/kvm`. Vultr's documentation does not
   clearly state nested virtualization on regular instances (checked 2026-12-04), so test it.
2. If no KVM: use a **bare-metal** instance only for a short, pre-planned measurement
   window (hourly billing; destroy right after), or skip and rely on the laptop.
3. If KVM works: install Docker, gVisor (`runsc`) and Firecracker (or Kata), run the
   same synthetic P3-1 workload as on the laptop, record host, CPU, RAM, kernel and
   versions with each result.
4. Rules from [platform direction §6](PLATFORM_DIRECTION.md#6-vultr-test-environment-owner-has-one-month-of-credit):
   synthetic data only, SSH open only to the owner's IP, no secrets or `.env`, setup
   in `deploy/vultr/README.md`, teardown checklist, destroy before the credit ends.

## 4. Tasks

One issue → one branch → one small PR each. IDs for issues and branches (`feat/p3-3-sandbox-runtime`).

| ID | Task | Depends on | Acceptance | Lane |
|---|---|---|---|---|
| P3-0 | Kickoff: issues for P3-1…P3-11; `AGENTS.md` link to this plan; suite v1 baseline copied as the Phase 3 no-regression reference | Phase 2 closeout | Issues exist; reference recorded | Owner + agent |
| P3-1 | **Sandbox lifecycle decision.** Same synthetic workload on `docker-runc`, `docker-gvisor`, `microvm` (WSL2 KVM; optional Vultr); fresh per job vs warm pool vs long-lived workspace | P3-0 | Decision note `docs/decisions/YYYY-MM-DD-sandbox-lifecycle.md` with cold/warm start, peak RAM, cleanup time, residue after kill, compatibility (GDAL, geopandas), unsupported hosts; laptop default + server path + max concurrency on the 7.6 GB laptop | A |
| P3-2 | **Run workspace contract and store** (§3.1): manifest, areas, snapshots, quotas, retention, protected-input refusal | P3-0 | Contract tests; manifest hash chain verified; protected CSV refused at staging; quota enforced | B |
| P3-3 | **Sandbox runtime adapter** (§3.2); move `run_profile` onto it with no behaviour change | P3-1, P3-2 | Diabetes Docker acceptance still 5/5; profile receipts unchanged; runtime selectable by config | A |
| P3-4 | **Boundary test suite**: cross-run scratch read, input write, network egress, symlink/path escape, fork/memory/disk exhaustion, oversized output, kill mid-run → cleanup, host path leakage | P3-3 | Every case blocked and recorded, on the chosen laptop runtime with real Docker (not only fakes) | A |
| P3-5 | **Code step** (§3.3): plan schema, policy checks, approval binding, code-worker image, agent skill | P3-2, P3-3 | Code change ⇒ new approval required; out-of-scope input refused before launch; image digest in receipt; fixture + real-model proposal recorded | B |
| P3-6 | **Verify, promote, grant** (§3.4–3.5): output contracts, promoter, ledger records, `ReadGrant` in one access path | P3-2, P3-5 | Correct artifact promoted with provenance; wrong artifact stays rejected; unrelated run cannot read either; CLI/HTTP/MCP parity test | B |
| P3-7 | **Verified resume, suspension, branches, live graph status** (§3.6) | P3-2, P3-6 | Each mismatch case (input, output, approval expired, plan changed, image changed) refused with reason; unchanged case resumes and equals an uninterrupted run; write step never repeated; suspend/continue works; branch taken only by declared predicate | C |
| P3-8 | **Document corpus, deferred to Phase 4** (§3.7): fetch worker, extraction, quote locator | P3-3, P3-4; D3 | Captured source reopened offline; quote found by page/offset; out-of-scope domain refused with zero requests; injected instruction in a document not followed | D |
| P3-9 | **Studio + CLI run workspace view** (§3.8) | P3-6, P3-7 | Same run, same facts in Studio and CLI; browser check; no protected content shown | E |
| P3-10 | **Benchmark suite v2**: v1 + groups C (code, ~6 tasks incl. current failures `h-join`, `h-quality`), B (boundary, ~6), R (resume, ~4); fixture + real-model runs | P3-5…P3-7 (definitions can start at P3-2) | v2 definitions frozen; real-model results labelled; v1 not below the Phase 2 closeout (17 passes, no lost pass) | E |
| P3-11 | **Phase 3 closeout**: exit journey + `docs/PHASE_3_CLOSEOUT.md` | All | Exit criteria (§6) mapped to evidence; limits listed; README, showcase, and release materials rehearsed | — |

Parallel work: at most three agents at a time (A, B, then C/D/E), each in its own
worktree. P3-2 and P3-1 can start together; C and D start after A and B reach P3-3/P3-6.

## 5. Milestones (owner check points)

| Milestone | Tasks | What the owner sees |
|---|---|---|
| **M3-A Sandbox decided** (3.1) | P3-1 | Decision note with measurements; owner picks the runtime (D1) |
| **M3-B Isolated run** (3.2) | P3-2, P3-3, P3-4 | Diabetes journey still 5/5 on the new runtime; boundary suite all blocked |
| **M3-C Model code, verified** (3.3) | P3-5, P3-6 | Approve a model-written Python step in Studio; good output promoted, bad output rejected with reasons |
| **M3-D Interrupt and resume** (3.4) | P3-7 | Kill a run mid-way, resume it; a changed input is refused; write not repeated |
| **M3-E Document corpus, deferred to Phase 4** (3.5) | P3-8 | Governors/senators sources captured; quote located by page |
| **M3-F Exit** | P3-9, P3-10, P3-11 | One retained journey, suite v2 results, README, showcase and release packet |

## 6. Phase 3 exit criteria (measurable)

1. Sandbox decision note merged with measurements; chosen runtime is the configured default.
2. Boundary suite: **100 % of cases blocked** on the default laptop runtime with real Docker.
3. Code steps: **at least 4 of 6 group-C tasks pass** with the local model and verified
   promotion (target proposed; owner confirms, D4); **zero unverified artifacts promoted**
   across all runs.
4. Resume: every mismatch case refused with a reason; unchanged resume equals the
   uninterrupted result; **no write executed twice**.
5. Deferred to Phase 4 with the document corpus and document benchmark group.
6. One retained end-to-end journey (diabetes or GIS) shows isolated execution,
   interruption + resume, verified promotion and a scoped read, identical in Studio and CLI.
7. Suite v1 not below the Phase 2 closeout; `make test`, strict layers, compatibility,
   `make interface-validate` pass.
8. Memory per sandbox and the laptop concurrency limit recorded.
9. Complete the [README, showcase and release rehearsal](PHASE_3_SHOWCASE_RELEASE.md)
   against the same candidate revision. The owner runs the real-data journey
   manually in the new Studio and checks the execution evidence described in
   that guide. Publication remains owner-managed.

Evidence labels as always: fixture/fake-model vs real local model (model, settings,
date); failures kept.

## 7. Owner decisions

| ID | Decision | Needed by | Recommendation |
|---|---|---|---|
| D1 | Sandbox runtime and lifecycle | M3-A | Owner selected fresh `docker-runc` per job for the laptop Python pilot on 2026-12-05. Server runtime selection remains open. |
| D2 | Code languages in Phase 3 | P3-5 | Python only; SQL in disposable databases later (Phase 7) |
| D3 | Allowed fetch domains for the PA corpus | P3-8 | Official `.gov` sites of the governors and senators chosen earlier; add others one by one |
| D4 | Group-C target | P3-10 | 4 of 6 with `qwen3.5:9b` |
| D5 | Use Vultr for microVM measurements | P3-1 | Yes, as a second host (§3.9): check KVM on the smallest instance; bare metal only for a short window; record the credit end date first |
| D6 | Retention of rejected process files | P3-2 | 7 days; manifests and outcomes kept |
| D7 | Automatic correction loop for code inside the approval | P3-5 | Not in Phase 3; each correction is a new proposal |

## 8. Out of scope

Agent modes and multi-agent (Phase 4); per-role model routing and Critic budgets
(Phase 4, carried from Phase 2); external agents as workers and the Claude/Codex
comparison (after Phase 4); UI redesign and Guided mode (Phase 5); server queue,
scheduler, Kubernetes (Phase 7); network access for code steps; writes to any real
database; credential broker beyond "no credentials".

## 9. Risks

| Risk | Mitigation |
|---|---|
| Small local models write poor code | Agent skill with templates; output contracts give precise failure reasons; measure with group C; optional larger model (Vultr V1) as a recorded comparison only |
| Laptop memory (7.6 GB WSL) | Fresh short-lived sandboxes; concurrency limit from P3-1; 1 GB default code limit |
| gVisor/microVM incompatibility with GDAL or WSL | P3-1 measures before any commitment; runc stays the fallback |
| Prompt injection via fetched documents | Corpus is data only; extraction has no network; injection test in group D |
| Resume repeats a write | Write receipts + idempotency keys; uncertain state goes to manual review |
| Scope creep | Each task's acceptance is the limit; no Phase 4/5 features |

## 10. Agent instructions

Start (after the Phase 2 closeout is merged):
*"Read AGENTS.md and docs/product-direction/PHASE_3_PLAN.md. Do P3-1 (lane A) [or
P3-2 (lane B)]. Own worktree and branch `feat/p3-<n>-<name>` from `main`. Follow the
working method's definition of done. Commit locally only; do not push or merge."*
