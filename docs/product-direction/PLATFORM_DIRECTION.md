# Platform direction — positioning, workers, external agents, test cloud, Kubernetes

Recorded 2026-11-23 from owner discussions. **Direction; not implemented except where
stated.** Decision: [2026-11-23 platform direction](../decisions/2026-11-23-platform-direction.md).
Related: [server autonomy](SERVER_AUTONOMY_DESIGN.md), [editions](EDITIONS_AND_INTERFACES.md),
[model providers](MODEL_PROVIDERS_PLAN.md), [GIS benchmark](GIS_BENCHMARK_PLAN.md),
[first post](LAUNCH_POST_PLAN.md).

## 1. Positioning

> **Governed agents for data operations:** they plan, run and **prove** work on
> databases and spatial data — as a single agent on a laptop, or as multi-agent
> services on a server or Kubernetes.

| Product type | Examples (as of 2026-11) | Relation |
|---|---|---|
| Interactive coding agents with skills | Codex, Claude Code (+ community GIS skills for QGIS/GDAL/PostGIS/spatial SQL) | **Partners.** Huge breadth; they write code and trust it. ActionCharter verifies and governs what runs on data; they can call our tools (MCP) or run as our workers |
| Personal/consumer agents | OpenClaw-style agents, Meta Muse | Different market |
| Decision models | TypeSafe Jev, OpenAI Decisions API | Possible **components** for fast routing decisions, subject to egress rules; never for authorization |
| **ActionCharter** | — | The layer that decides what runs on the data and proves the result; strongest where no human is watching (backend, scheduled, unattended) |

Do not compete on breadth of hand-written operations. Compete on **independent
verification, deterministic authorization, data-egress control, audit and unattended
operation**. Market facts above were checked on 2026-11-23 and will change.

## 2. Editions and agent modes

| | Personal (client) | Platform (server / Kubernetes) — main product |
|---|---|---|
| Agent mode | **Single agent** by default; simple | **Multi-agent services** (planner, executor, critic, monitor, …) |
| Work | Ad-hoc GIS/data work; demos; on-ramp | Scheduled and event-driven data engineering and administration (PostGIS/PostgreSQL loading, validation, schema drift, quality monitoring, grid data) |
| Runs on | Laptop, local model | Docker Compose single node first, then Kubernetes |

Phase 4 delivers single-agent as the Personal default; multi-agent is a Platform feature.

## 3. Workers: one control layer, several kinds of worker

```
Request → planner / policy / approval (ours)
   → worker:  typed operation  |  own sandbox code  |  external agent (Codex, Claude Code, …)
   → process area → OUR independent checkers → promote verified result → ledger
```

| Worker | Breadth | Data location | When |
|---|---|---|---|
| Typed operation (exists) | Narrow, fully trusted code | Local | Now |
| Own sandbox code: model writes GDAL/SQL/Python in the run's process area | Broad | Local/on-site model | **Phase 3** (main breadth strategy) |
| External agent in an isolated container | Broadest | Vendor cloud — synthetic/public data only via the egress gate | **Phase 6** (optional adapter) |

Rules for every worker: writes only to its process area; no credentials except what
the broker issues for that run (external agents get only their vendor API key); network
limited to what the run needs; **nothing is promoted until our checkers verify it**;
the ledger records which worker produced what. The same rules make another vendor's
agent safe to use on our platform.

Reverse direction (Phase 6, or earlier for the checker): publish the GIS output
checker as an MCP tool / agent skill so Codex and Claude users can verify their own
spatial work.

## 4. Claude and OpenAI models (task X1)

> **Postponed 2026-12-03:** X1 and X2 wait until agent modes (Phase 4) are ready; planned after the Phase 4 exit ([decision](../decisions/2026-12-03-postpone-external-agent-comparison.md)). The design below is unchanged.

Owner decision: use API models from Anthropic and/or OpenAI **before Phase 3**, with
the option to enable only one to save tokens and cost.

How, with what exists (no new adapter required):
- Provider profiles (M1) speak the OpenAI-compatible chat API. **OpenAI**: a `public`
  profile pointing at the OpenAI API. **Anthropic (Claude)**: through a **LiteLLM
  gateway** profile (LiteLLM already qualified locally in M3c) that translates to the
  Anthropic API. A native Anthropic adapter remains M4 (Phase 6) only if needed.
  Check per model which parameters the chat endpoint supports (some newest models
  require newer API styles for certain features).
- One or both: each vendor is its own profile; the run or benchmark selects one; the
  other stays disabled. Default: one vendor at a time.
- Cost control: per-profile spending cap and call/token limits; record reported tokens
  and cost per run; benchmark runs state the cap in advance.
- Data: `data_allowed` for public profiles stays `none`/synthetic-only — **only
  synthetic or public fixtures** (GIS pilot, benchmark fixtures). The egress gate
  refuses anything else before the network call. Owner health data and private files
  never go to these profiles. (This is the bounded exception to the 2026-11-06
  deferral of cloud models for project data.)
- Keys: environment variable or `.secrets/` file referenced by name; leak scan (M2)
  must pass.

Acceptance: one GIS pilot task and one benchmark suite run through each enabled
vendor profile; refused request for non-synthetic data with zero upstream requests;
tokens/cost recorded; no key in logs/evidence.

## 5. External coding agents — comparison experiment (task X2)

> **Postponed 2026-12-03** with X1 (see section 4). Not used in the first post.

Run outside the product, by script or by hand: give each of the ten GIS pilot tasks
(synthetic fixtures) to **Claude Code and/or Codex** in a fresh temporary folder inside
a container (no access to the repository, home directory, `.env` or `.secrets`), collect
the output files, and score them with **our existing independent checkers**. Compare
with ActionCharter's own pilot results.

Record per tool: exact version, model, date, settings, whether a GIS skill was
installed, cost, every failure. Synthetic fixtures only. Check each vendor's terms for
automated use. Results are labelled *external agent, synthetic fixtures*. Details and
post outline: [GIS benchmark plan](GIS_BENCHMARK_PLAN.md#external-agents-and-api-models-2026-11-23)
and [launch plan](LAUNCH_POST_PLAN.md).

## 6. Vultr test environment (owner has one month of credit)

Purpose: test what the laptop cannot, without production commitments. Record the
credit end date in `context/WORK_RESUME.md` and plan work to finish before it.

| Use | Setup | What it proves |
|---|---|---|
| **V1 Private-cloud model** | GPU instance running **vLLM** (OpenAI-compatible server with an API key) and a larger open-weight model than the laptop can run, sized to GPU memory | `onsite`/private-cloud profile works over the network (M3c remote host, currently unqualified); speed and pass rate vs the local 4B/9B models on the GIS pilot and suite v1 |
| **V2 Gateway** | LiteLLM in front of the vLLM model (and optionally the Claude/OpenAI profiles) | Organisation-style gateway with keys, quotas and logs |
| **V3 Kubernetes prototype** | Single-node k3s (or Vultr managed Kubernetes) with a disposable PostGIS | Early check of the Phase 7 design: a run as a Job, namespace, service account, network policy (section 7). **Prototype only**; Phase 7 still starts with Docker Compose |
| V4 Disposable databases | PostGIS instance for GIS suite read-only/receipt tasks | Database tasks without touching anything real |

Rules:
- Synthetic or public data only; never owner health data, secrets or `.env` files.
- Firewall: SSH and API ports open **only to the owner's IP**; TLS or SSH tunnel for the
  model API; API key required.
- Spending cap and billing alert; **shut down GPU instances when idle**; destroy
  everything before the credit ends; keep a teardown checklist.
- Infrastructure described in files (`deploy/vultr/README.md`, compose/k3s manifests);
  no credentials in the repository.
- Results labelled with host, GPU, model, quantization, settings and date.
- Order: V1 → V2 (benchmark value first) → V3 if time remains.

## 7. Kubernetes design (Phase 7 target)

Start with Docker Compose single node; Kubernetes is the second implementation of the
same worker, queue, storage and secret interfaces.

| Concern | Kubernetes mapping |
|---|---|
| Packaging | Helm chart; versioned images; air-gapped bundle later |
| Control plane | API + orchestrator Deployment; PostgreSQL (operator such as CloudNativePG, with PostGIS) for state, queue and ledger; object store (MinIO/S3) for artifacts |
| Runs / workers | **One Kubernetes Job (pod) per run step or run**; resource requests/limits; time limits; read-only root filesystem; non-root |
| Isolation | Namespace per project/tenant; **NetworkPolicy default-deny** with egress only to the model gateway and the run's allowed databases; stronger isolation via `RuntimeClass` (gVisor, or **Kata Containers = MicroVM per pod**, matching the MicroVM sandbox direction) |
| Authority (second enforcement layer) | **ServiceAccount + RBAC per autonomy level** (L1 read-only, L2 staging-write, L3 production-write with rollback; **L4 not assumable by automation**); database roles per level |
| Credentials | Credential broker issues short-lived per-run credentials (Vault or External Secrets); never mounted into the model/agent process |
| Models | Model gateway Deployment (LiteLLM-style) to vLLM/Ollama on GPU nodes or approved external profiles |
| Triggers | CronJobs/scheduler and event intake feeding the queue (registered automations) |
| Observability | Content-free run timeline; optional OpenTelemetry export ([workflow runtime](WORKFLOW_RUNTIME.md)) |
| Admin | Kill switch per automation and global; circuit breakers; quotas per namespace |

Focus: **data operations running on Kubernetes**, not cluster operations — Kubernetes
cluster-operations agents already exist.

## 8. Timing summary

| When | Work |
|---|---|
| Done 11-29 | GIS pilot, first post (without X1/X2) |
| Vultr month | Optional: V1 → V2 → (V3); not a phase gate |
| Phase 2 | Continues per [PHASE_2_PLAN.md](PHASE_2_PLAN.md) after the post |
| Phase 3 | Own sandbox code worker with verified promotion |
| Phase 4 | Single-agent Personal default; multi-agent for Platform |
| After Phase 4 exit | X1 API profiles + X2 Claude/Codex comparison, 40-task spatial comparison (postponed 2026-12-03) |
| Phase 6 | External agents as optional workers; MCP tools including the GIS checker; M4 adapters if needed |
| Phase 7 | Platform: Docker Compose, then Kubernetes per section 7 |
