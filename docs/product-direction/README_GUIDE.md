# README guide — how to keep the front page good

Recorded 2026-12-11 (owner request); updated 2026-12-17 to match the README merged in PR #120.
Several task PRs had changed it piece by piece, and it shrank to a GIS-only demo note.
This guide keeps it complete and honest. **Every agent follows it before touching
`README.md`.**

## Who the README is for

1. **Hiring managers and engineers** looking at the owner's work: within 30 seconds
   they should understand the problem, the design idea and the evidence. The README
   should also show the engineering depth: architecture, safety design, benchmark
   method and full-stack work.
2. **Potential users** (data engineers, data scientists, GIS analysts): what it does
   today, and how to start it.

## Required structure (keep this order)

| # | Section | Content rule |
|---|---|---|
| 1 | Title + one-paragraph pitch | "Governed AI agents for data work that has to be right" or equivalent; the core principle in one sentence |
| 2 | Screenshot | One current Studio image (see owner tasks below); link to a walkthrough |
| 3 | Why I built it | First person is fine (portfolio); the concrete data problems (patient vs encounter counts, wrong CRS) |
| 4 | How it works | One text diagram from request to proposal, policy, approval, execution, verification, evidence and Critic; 4 bullets of principles |
| 5 | What it does today | Table by area; **only verified, merged capabilities** |
| 5b | Worked examples | One tabular (hospital encounters) and one spatial (Boston streets / flood exposure) walkthrough with screenshots |
| 6 | Evidence | Table of measurements with model, dataset and links to result files; keep failures and limits |
| 7 | Quick start | Tested commands only; say what is optional (Docker, PostGIS) |
| 8 | Architecture | Stack + layers + isolation + models, short; link to `context/ARCHITECTURE.md` |
| 9 | Status and roadmap | Phase table, one line per phase |
| 10 | Known limits | Honest, short |
| 11 | How it relates to other agent tools | Complement, not attack; no company criticism |
| 12 | Documentation links, names, author, licence | — |

Length: about 250–320 lines (PR #120 is about 290). History and long explanations go to `docs/`, not here.

## Rules

- **Do not rewrite or shrink the README in a feature PR.** A feature PR may change at
  most: one row in "What it does today", one row in "Evidence", and the Phase status
  row. Larger changes need their own `docs/readme-*` PR that follows this guide.
- Numbers come only from committed result files (`benchmarks/results/`, closeouts).
  Each number states the model and links to its evidence. Label fixture results as
  fixture; never present them as real-model results.
- Unmerged or in-progress work goes in the roadmap row, never in "What it does today".
- No internal process words on the front page (checkpoint, slice, P3-5, worktree).
- No claims of "first", "only" or "best"; no criticism of other companies.
- Keep the limits section. Honesty is part of the pitch.
- Commands in Quick start must have been run on a clean checkout before release
  ([release checklist](PHASE_3_SHOWCASE_RELEASE.md) when merged).
- Never include private data, local paths, keys, or the owner's health files.

## When to update

| Event | Update |
|---|---|
| Phase closeout merged | Evidence table + Status row + limits |
| New capability merged and verified | One row in "What it does today" |
| New benchmark confirmation | Evidence row (replace, keep the baseline for comparison) |
| Phase 3 code worker merged | Capability row "Model-written Python in a sandbox, promoted only after verification"; remove it from limits |
| Release / package | Quick start, version badge |

## Owner tasks (not doable by agents alone)

- [ ] **Screenshots** (1600 px wide, light theme, synthetic or public data only):
      (a) Plan & approve with the exact plan; (b) Results with checks passed and the
      evidence panel; (c) diabetes report with traceable numbers. Save under
      `docs/assets/`; the agent wires them in.
- [ ] Optional **60–90 s GIF or video** of one journey (ask → approve → verified result).
- [ ] Add a **LinkedIn or personal site link** next to "Built and maintained by".
- [ ] GitHub repository settings: *About* description ("Governed AI agents for data
      engineering, data science and GIS — plan, run and prove"), topics (`ai-agents`,
      `gis`, `data-engineering`, `llm`, `governance`, `postgis`, `ollama`), and pin the
      repository on the profile.

## Positioning notes for interviews and posts (2026-12-11)

Similar-looking products exist: agent hubs (for example HubSpot's Agent Hub for
business agents with shared CRM context, and enterprise "agentic hubs" with human
review of risky actions), coding agents with sandboxes and approvals (Codex,
Claude Code), and database vendors adding agent governance (for example EDB's
in-database agent governance, CData's policy engine). Market facts change quickly;
re-check before quoting them.

| ActionCharter strengths | ActionCharter weaknesses |
|---|---|
| **Independently verifies the data output** (GIS, tabular, PostGIS checks), not only whether an action was allowed | Small breadth: registered operations; model-written code is still Phase 3 |
| Deterministic authorization bound to the exact plan digest; model text never grants authority | Local small models: slow long requests, 4 benchmark timeouts, Critic often times out |
| Data-specific safety: Data Card, small-count suppression, data-class egress gate | Single user, local only: no login, multi-tenant server, connectors or marketplace |
| Local-first and open source; works fully offline with any OpenAI-compatible model | One developer; no customers or production deployments yet |
| Measured honestly: 27-task benchmark (8 → 17), full-dataset journeys, about 3,340 tests, published failures | Setup friction (Python, Node, Ollama, Docker); UI still being redesigned |
| Complements hubs and coding agents; can expose its checks over MCP (Phase 6) | Governance alone is becoming common in big platforms, so the strength is the **combination** with output verification on data |

One-line interview pitch: *"I built an agent platform where the model only proposes.
Deterministic code authorizes, runs in isolation, independently verifies data and GIS
outputs, and records evidence. I measured it on a 27-task benchmark with a local model
and took it from 8 to 17 passes."*

Agent instruction: *"Read AGENTS.md and docs/product-direction/README_GUIDE.md. Update
README.md only as the guide allows, in branch `docs/readme-<topic>`. Commit locally only;
do not push or merge."*
