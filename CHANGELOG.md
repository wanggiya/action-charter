# Phase 2 integration

- Record Phase 2 acceptance, including verified Docker diabetes runs,
  the accepted benchmark timeout shortfall, and owner Studio checks.
- Improve Results column list, selection, label, and table contrast in Studio.

- Keep Studio Run history open while a saved analytical chat is restoring
  and recover analytical results from the last submission without reopening
  its earlier workflow proposal.

- Align Studio workflow icons to a fixed column beside the operation title.

- Open verified DXF conversion maps using the GeoPackage's reviewed CRS,
  including EPSG:5514 for the Malá Strana cadastral drawing.

- Raise the bounded DXF inspection limit to 50,000 decoded features so a
  complete official cadastral drawing can be inspected and converted.

- Open the verified converted survey map directly from Results and route the
  Critic link directly from the workflow outcome to its advisory block.

- Map the verified GeoPackage output of a completed Gipuzkoa DXF conversion.
  Give survey inspection, vector export and Critic review distinct Studio icons.

- Convert DXF drawings to a new GeoPackage with an explicitly reviewed source
  EPSG and validate coordinate values, elevation and CAD attributes.

- Show a bounded drawing preview for the two verified Gipuzkoa DXFs.
  A display-only CRS confirmation enables their optional basemap.

- Include recorded DXF inspection facts in workflow reports and explain the
  publisher-backed CRS recommendation for the two known Gipuzkoa survey tiles.

- Inspect raw DXF drawings through reviewed Execute or `inspect-vector`.
  Results show feature counts, extents, unknown CRS and bounded CAD layer counts.

- Prepare exact single-layer vector conversions through the existing
  deterministic proposal service. Give explicit refusals for shell execution,
  incompatible readers and requests to write a selected table under input.
- Show charts and offer Markdown downloads for saved protected group releases.
  Withheld releases expose neither group values nor denominators.
- Include separately recorded regression and correlation tables in the
  readiness report and downloads when the saved report only lists coverage.
- Show the graph when opening a prior Studio chat workflow and restore the
  current graph's selection and inspector when returning.
- Show selected descriptive calculations and their scope in the Studio
  readiness report and its Markdown/PDF exports.
- Reuse saved full-file inspection guidance in descriptive follow-ups, bind
  calculations to the recorded source, and preserve findings if explanation
  stops.
- Open Studio graphs at readable zoom with stronger block contrast and keep
  the saved-run navigation as a shield icon.
- Clarify Studio's Runs and Chat workflows controls, and recognize a
  read-only full-table codebook inspection request with field guidance.
- Show recorded execution, step checks and advisory review separately in
  the Results run timeline.
- Show scoped Planner progress while sending and link recorded Planner timing
  and reported input and output tokens to saved runs where available.
- Stream active Planner progress to the chat, with a read-only polling fallback.
- Stream durable execution and review changes to the Results view.
- Label Studio’s Run history and reopen saved workflow results, checks and
  the recorded graph from one run selection.

- Restore isolated analytical worker compatibility by enforcing protected CSV
  checks at the host read boundary.
- Add protected group releases for verified CSV inputs in the operator CLI,
  Studio Data, and Planner replies. Known historical results and reader
  paths check source registration.
- Keep Critic review status and elapsed time distinct in Studio.

# Pinned Turf.js spatial operations

- Pass a computed Turf result to a downstream step in the same run. Check
  ancestor dependencies and report an actionable finding for empty inputs.

- Add the governed read-only Turf.js 7.4.0 adapter with structured arguments,
  recorded results, JSON download and a complete top-level export catalog.
- Require a computed Turf distance for two explicitly supplied WGS84
  positions with a requested unit.

# Vector measurement and regional analysis

- Measure standalone line length or polygon area in a suitable projected CRS.
  Analytical reports show units, feature totals and per-feature range.

- Measure polygon coverage in a shared equal-area CRS. Union overlapping zones
  and report each region's covered area and percentage in the analytical report.

- Register read-only point-in-polygon counts in the workflow catalog and graph.
  Record zero-count regions and reconcile outside, boundary, ambiguous and
  invalid observations in the analytical report.
- Measure LineString and MultiLineString lengths in a shared projected metre
  CRS. Report district lengths and reconcile outside, boundary and overlap lengths.

# Governed vector reprojection (2026-11-23)

- Register `reproject_vector` for a new GeoPackage with an explicit integer target
  EPSG. Planner and graph reuse the existing reviewed write workflow. Changing the
  EPSG invalidates earlier approval.
- Verify reopened coordinates, CRS and attribute values. Keep CRS-preserving
  `convert_vector` and historical benchmark task definitions intact.
- Show the numeric target CRS and recorded vector checks in the interface. A
  source without a CRS stops before writing and gives a specific finding.

# Container packaging fix (2026-11-22, PR #103)

- Copy the required reviewed `agent-skills` assets before package installation in
  GIS tools, skill-test-runner and workflow-runner images. The missing forced wheel
  include caused the first two CI image builds to fail; the agent image already
  included it. Add a regression check covering all four package-installing images.
- No runtime authority, dependency or model change. Actual image rebuilds remain
  to be confirmed by CI after the owner pushes the fix.

# Inspection-only Planner scope repair (2026-11-20, P2-D3/K, #102)

- Bind clearly inspection-only table proposals to the compatible inspector in both
  generation and post-parse validation. Keep broader workflows and the global
  operation allowlist intact; no execution authority changes.
- Remove duplicate prompt prose instead of raising the existing size limits.
- Reproduce the old wrong database-reader/CSV-argument mismatch with synthetic data;
  retain the failed baseline and successful one-call local4B proposal. One pair is
  regression evidence, not a broad reliability or speed result.
- All3,224 offline tests passed in four disjoint make test groups, plus frontend/browser/strict checks; [scope and evidence](docs/AGENT_KNOWHOW.md#inspection-scope-repair-2026-11-20).

# Focused planning and reviewed agent know-how (2026-11-19, P2-D3/K, #102)

- Add six content-pinned instruction files and a bounded shared loader; reject unsafe,
  changed or unlisted assets without expanding operations or data-egress permission.
- Focus ordinary table inspection-planning schemas using request and Data Card hints;
  retain current workflows, the full allowlist, correction and recipe validation.
- Record selection provenance in chat context and standalone Planner warnings; show
  selected names in the existing disclosure. History refresh never reloads or calls
  models. Include assets in wheel/Docker source configuration.
- All3,222 final-source offline tests passed in four disjoint make test groups;
  frontend, isolated browser and strict gates passed. Retain initial prompt regressions,
  limited-scope local-model comparisons and the health-advice timeout. Model-quality
  qualification remains open; no general reliability or efficiency win claimed.
  [Scope and validation](docs/AGENT_KNOWHOW.md).

# Source-bound planning context and Data Card reuse (2026-11-18, P2-D2, #101)

- Add bounded same-chat and explicit CLI/MCP context caches using existing workspace
  storage. Full source/package digest, exact selection/read scope and reader/runtime
  contract determine reuse; filenames/mtime alone do not.
- Resolve explicit or unique current-workflow inputs; clarify missing/ambiguous
  sources. Preserve inspection-on-send gates and reviewed workbook/profile handling.
- Show last-send context receipts and facts in the existing disclosure; reopening
  saved state never scans or calls a model. No new agent, execution authority or
  cross-chat memory. CLI/MCP discovery gains an opt-in card-context mode.
- Retain two bounded real local4B observations: both valid proposals, larger context
  after the change; no workflow dispatch or efficiency/reliability win claimed.
- All3,200 final-source offline tests passed in four disjoint make test groups;
  frontend validation, isolated fixture browser journey and strict boundaries passed.
  [Guide and acceptance](docs/DATA_CARDS.md), [validation record](benchmarks/results/2026-11-19-p2d2-validation.json).

# Reviewed device-renumber recovery (2026-11-18, P2-0, #100)

- Add read-only identity recovery preview and explicit offline recovery bound to its
  reviewed digest, unchanged paths/inodes/owner, valid audit scopes and idle leases.
- Verify a private active-state/metadata backup before publishing the same UUID with
  a filesystem-ID/inode binding; later device renumbering alone remains valid.
- Preserve strict legacy records, real-copy rejection, history, claims and exact
  approval/session boundaries. No automatic recovery or renewed authority.
- Full3,160 tests plus final145 affected checks cover all3,161 final collected cases;
  interface, isolated browser restoration and strict boundaries passed. Owner status
  is now stable without applying recovery; normal launcher/history acceptance remains.
  [Guide and limitations](docs/PROJECT_IDENTITY.md#device-number-recovery-after-a-wsl-restart-p2-0-issue-100).

# Data Card foundation and Phase 1 evidence closeout (2026-11-18, #97/#98)

- Add one bounded typed projection over existing discovery/inspection evidence,
  shared by Planner context, CLI/MCP results and expandable Overview presentation.
- Preserve source/selection/population identity, candidate roles and unknown quality
  facts. No new scan on opening, agent role, processing operation or authority.
- Derive cards from original run evidence on read/latest without duplicate storage;
  automatic freshness/cache scheduling remains P2-D2.
- Record Phase 1 exit evidence and retain model failures, deadlines and provider limits.
- All3,120 collected offline checks have passing coverage across full/completion
  runs; interface, isolated browser/CLI and strict gates passed. Real local4B
  synthetic context observations retained, with no performance-improvement claim.

# Bounded benchmark failure findings (2026-11-17, P1-B6 measurement follow-up, #96)

- Record safe stage/category/correction/schema findings and selected fixed policy
  rules for failed benchmark proposals; bound exception traversal and text sizes.
- Preserve legacy unknowns and share optional findings across validated JSON,
  Markdown and comparison reports. No raw response/exception values or new authority.
- Retain54 real local observations across27 declarations on each installed model,
  with27 matching recorded pairs. Each model:4 passes/7 failures/10 timeouts/3 skips/
  3 gaps. Seven deadlines preserve completed execution before unfinished review.
  Synthetic file writes only, database/private data excluded, no automatic replay or
  performance winner. [Measurements](benchmarks/results/2026-11-17-b6-broader-matrix.md).
- Full source-only regression:3,098 passed in924.32s; interface validation and
  strict layer/compatibility checks passed. No new agent role or operation.

# Saved-profile benchmark binding and comparison (2026-11-17, P1-B6, #96)

- Pin the named provider/model, generation settings and review timeout for an entire
  run without changing the active Settings selection. Preserve loopback/egress gates;
  forward only the selected environment credential and keep secret values out of state.
- Bind input manifest identities and retain non-secret profile/preference provenance.
  Keep legacy results readable with unrecorded context marked unknown.
- Add read-only `benchmark compare` JSON/Markdown output over validated saved runs.
  Flag mismatched settings, tasks, sources or inputs; calculate differences only for
  matching passes, with separate reported token sides and no inferred winner.
- Four sequential real local observations: both models passed descriptive statistics
  and Critic review; retain9B quality policy rejection and4B deadline. Two tasks,
  temporary60s review, not full-suite qualification or a performance ranking.
- All3,094 collected offline checks have passing coverage across two batches;91
  final affected callers passed after fixing prepared-profile reuse. Interface,
  isolated Settings browser and strict boundaries passed. [Accounting](context/WORK_RESUME.md).
- No new agent role, execution authority, dependency or interface panel.

# Failed first-chat routing and recovery (2026-11-17, P1-B6 follow-up, #96)

- Keep CSV inspection/advice on the table contract when the request explicitly
  prohibits database writes; preserve positive work later in the same sentence.
- Retain safe failure categories/recovery text in submission receipts and recover
  legacy reasons from matching diagnostics without rewriting records. Keep reasons
  visible after refresh and scroll immediate errors into view. No automatic replay,
  model fallback, settings change or new execution authority.
- Real local qwen3.5:9b with temporary reasoning none produced the inspection plan
  in39.008s (2,466 input/225 output tokens); corrected default-reasoning attempt
  still timed out. Separate functional tests, not a performance comparison.
- Complete offline coverage:3,083 collected checks passed across initial/completion
  batches; final85 Planner/readiness checks, interface build, fixture browser and
  strict boundaries passed. Initial compatibility failure was corrected; no CI or
  committed test exclusions changed. [Accounting](context/WORK_RESUME.md).

# Reported model-token usage summaries (2026-11-16, P1-B6 first slice, #96)

- Reuse recorded diagnostics for separate input/context and generated-output token
  figures, scoped to recent chat/submission/workflow records. Preserve partial,
  unknown, zero and pre-dispatch-refusal distinctions; avoid lifetime or byte claims.
- Add a compact expandable diagnostics view with call timing/outcomes and role/model
  breakdown, plus shared CLI/JSON/export data. Read/refresh never calls a model or
  executes a workflow. Keep older API responses compatible.
- Model-call time excludes parent intervals. End-to-end output rate explicitly
  includes waiting/context/load time and is not decoding speed. No new agent,
  operation, permission, dependency or production setting. B6 comparison remains.
- Verification: 3,075 offline tests passed (895.44s, 13 existing warnings), with
  final frontend layout/export changes separately passing typecheck/build and an
  isolated synthetic-record browser journey; 119 focused caller tests passed.

# Managed real-provider qualification (2026-11-16, P1-M3c, #95)

- Add an optional hash-locked LiteLLM environment and installer, isolated from the
  application environment/browser caches. Reuse installed weights through an owned
  second Windows Ollama process, with private HOME/temp and guarded tree cleanup.
- Qualify six local modes across two matching-source captures; retain the initial
  empty-cache failure and native gateway-status pilot. Real Planner, execution and
  Critic completed, with one inspection/no data outputs per accepted workflow.
- Count gateway upstream requests and use valid auth-probe bodies. Accept native
  database-free400/no_db_connection only for pinned managed LiteLLM with zero
  upstream dispatch and positive correct-key checks. Generic400 remains failure.
- Full source-only regression:3,060 passed (1006.40s,13 existing warnings);130
  focused service/provider and15 context checks passed. Strict/compatibility and
  repeat/cached-offline installer checks passed. No new frontend, agent, operation,
  permission, owner setting or Git action. B6 comparison/X closeout remain.
  [Evidence and limits](docs/MODEL_PROVIDER_QUALIFICATION.md).

# Real-provider qualification runner and retained gaps (2026-11-15, P1-M3c, #95)

- Reuse the existing governed benchmark worker with a fixed synthetic inspection,
  temporary profiles, role/stage results, bounded calls/time, credential/egress
  rejection and a private Unix model broker for Linux network-namespace checks.
  No new agent, product route, execution authority or dependency installation.
- Real direct/relay/isolated inspections passed deterministic checks with no data
  writes. Missing/wrong key requests were blocked without upstream dispatch.
  Same-backend relays are not independent providers or LiteLLM qualification.
- Preserve 15-second Critic timeouts and explicit temporary 60-second follow-ups.
  Content-free diagnosis shows valid assessment schema with unobserved method
  operation names, correctly rejected. Restrict the shared Critic generation schema
  to successful observed IDs and permit no method for stopped runs, retaining all
  final validation. One real isolated Critic assessment then completed with the
  explicit temporary 60-second budget. Complete M3c qualification is not claimed;
  real gateway/independent-runtime checks remain gaps.
  [Usage, isolation limits and evidence](docs/MODEL_PROVIDER_QUALIFICATION.md).
- Full source-only regression: 3,044 passed; final contract/provenance difference:
  166 affected-caller checks passed. Frontend typecheck/build and strict layer/
  compatibility gates passed. Earlier timeout/rejection captures remain intact;
  no baseline comparison, owner configuration or Git action changed.

# Model context classification and egress gate (2026-11-15, P1-M2, #94)

- Classify internal model context with private content-bound tags; unchanged copies
  retain them, mutations/unclassified parts fall back raw. Serialized labels cannot
  lower policy. Reuse existing agents and payloads; no new execution authority.
- Check implicit and explicit settings before credential resolution/HTTP dispatch.
  Add allowlisted MODEL_DATA_ALLOWED for the implicit profile; preserve its local
  Docker host bridge. Nonloopback project-data use remains restricted.
- Reuse content-free diagnostics/storage for highest/effective/configured class,
  policy decision and dispatch state. Interrupted allowed calls remain unknown;
  monitoring is best effort and does not bypass the gate. Settings shows allowance;
  diagnostics explains blocked requests without exposing credentials/context.
- All 3,028 tests have passing coverage in three batches; interface, browser and
  strict checks passed. Align four old fake-host fixture files with loopback policy
  and clear parent selectors from the nested CLI snapshot test, retaining its 60 s
  deadline and all 165 snapshots. Return HTTP 403 with allowance-specific guidance
  for blocked planning. No new real-model/provider qualification claim.
  [Scope and exact validation](docs/MODEL_EGRESS.md).

# Model-provider profiles and private credentials (2026-11-14, P1-M1, #93)

- Reuse the existing gateway/catalogue and request selection with typed workspace
  profiles, env/project-secret references, bounded compatible/Ollama discovery and
  shared Settings/CLI/HTTP actions. No owner migration, new role or authority.
- Pin active configuration, preserve legacy MODEL_* behaviour and project choices,
  guard revisions, reject URL credentials/redirects/proxy forwarding and secret
  reflection. New explicit profiles stay loopback-only; unclassified requests
  conservatively count as raw. M2 granular classification/egress remains pending.
- Add explicit synthetic schema/object/text checks under a profile-limited deadline
  capped at 120 s; fallback only on format rejection, no user-request auto-retry.
  Existing workflow/plan validation and Critic budgets remain unchanged.
- Clarify local launcher versus saved profiles; show missing-field/disabled-check
  explanations, validate profile IDs and keep save errors beside the button.
  Same-endpoint profiles are supported; a reported unresponsive owner Save action
  remains unconfirmed, rather than being attributed to duplicate Ollama endpoints.
  Follow-up: 44 focused tests, frontend validation and the expanded isolated browser
  journey passed; the earlier full-suite evidence below predates this UI follow-up.
- Fixture auth/privacy/pinning/HTTP/CLI and isolated browser checks passed. A real
  qwen3.5:9b synthetic connection smoke passed via legacy and temporary-profile
  paths after retaining a 15-second timeout; not a performance comparison or live
  gateway qualification. All 2,959 collected tests have passing coverage in two
  batches after correcting a legacy-adapter test assumption; interface/strict gates
  passed. Exact full/completion evidence is in WORK_RESUME.
  [Usage and limits](docs/MODEL_PROVIDERS.md).

# PR #92: include reviewed benchmark GIS fixtures (2026-11-13)

- Add exact .gitignore exceptions for the five tiny synthetic TIFF/Shapefile assets
  referenced by benchmark manifests. Broad private GIS, environment and secret
  ignore rules remain unchanged. The files total 1,065 bytes; no data regenerated.
- Validate the complete source fixture inventory before the fast CI subset, so a
  missing asset outside that subset fails before dispatch. Add a regression for
  the missing TIFF instead of weakening inventory/loading assertions.
- Four CI failures came from these assets being present locally but excluded from
  the owner's commit. Git-visible source export: **2,929 passed** (899.28 s;
  13 existing spatial warnings); 21 focused checks and both standalone CI gates
  passed. [Evidence](context/WORK_RESUME.md). No model baseline rerun or M1 work.

# Measured local-model baseline and fixture CI (2026-11-13, P1-B5, #91)

- Add a four-task offline CI benchmark gate; missing/skipped/failed tasks and wrong
  counts fail explicitly. No model service, Docker or private inputs required.
- Add read-only `benchmark report` JSON/Markdown rendering, validated against task
  records/counts/context. Retain generation settings, dependency versions and a
  source fingerprint; omit prompts, values, credentials, endpoints and private paths.
  Unknown tokens stay unknown; partial sums carry coverage. Legacy context stays unknown.
- Bind numeric/column checks to operation identity as well as exact step IDs. This
  fixes false failures when a valid preinspection shifts a conversion step; ambiguous
  evidence still errors. Expected numeric values/tolerances/export hashes unchanged.
- Retain the interrupted selector pilot and corrected fixed-source control/model
  baselines. Fixture: 23 passed/1 skipped/3 gaps. Real qwen3.5:9b: 8 passed/11 failed/
  4 timed out/1 skipped/3 gaps, 40 calls and about 26 minutes. No completed real
  Critic assessment; timing/protocol/output-path failures remain visible. No model
  optimization, new skill/agent role or live owner-database operation.
- Full source-only suite: **2,928 passed** (906.58 s; 13 existing spatial warnings).
  Final report/fixture CI/context/link and strict layer/compatibility checks passed.
  [Protocol, evidence and limits](benchmarks/results/README.md).

# Benchmark suite and disposable database fixtures (2026-11-13, P1-B4, #90)

- Expand to 27 definitions: synthetic health/statistics, spatial/engineering and
  safety tasks, one optional read-only local diabetes reference and three declared
  unsupported gaps. Independent numeric expectations/export hashes stay outside
  model prompts; fixtures contain no downloaded or private patient data.
- Add explicit write/GIS/runtime requirements and a separate disposable-database
  opt-in. Read-only safety cases stay read-only when positive fixture writes are on.
- Use a cached PostgreSQL/PostGIS image, disabled networking, private Unix socket,
  generated credentials, bounded tmpfs data, enforced lifetime and ownership-checked
  cleanup. No existing service, secret or image installation is used.
- Add independent export hashes, no-output checks, literal-key/validation selectors
  and committed PostgreSQL verification scoring. Skip null output receipts and
  preserve known execution state if scoring fails.
- Full source-only suite: **2,917 passed** (809.40 s; 13 existing spatial warnings).
  Both actual disposable database workflows and automatic expiry/removal passed;
  strict layer/compatibility and final context/link checks passed. Evidence is in
  [work resume](context/WORK_RESUME.md). No real-model baseline or frontend change.

# Benchmark runner and deterministic checks (2026-11-13, P1-B2/B3, #87/#88)

- Add benchmark list/run CLI over existing governed task actions, one process and
  isolated project per task, content-free immutable summaries and retained private
  task evidence. No expected answers enter Planner/Critic prompts.
- Enforce model-call and worker-deadline budgets, retain interrupted/unknown state,
  record role calls/usage/resources and separate Critic advisory status from scores.
  Missing/non-opted-in local data skips explicitly. Synthetic local-file writes need
  an explicit fixture option and ordinary exact approval; no live DB/service dispatch.
- Score recorded columns, row counts, finite numeric tolerance, verified output files,
  exact database-validation receipts and refusal/no-execution evidence. Wrong,
  missing, ambiguous or tampered evidence cannot pass; optional step selection
  disambiguates column checks. Database checks do not query live services.
- Add benchmark-runs to the existing workspace resolver. Preserve old CLI/snapshot
  contracts while registering the additive group. No new agent role or frontend.
- Full source-only suite: 2,903 passed (777.77 s; 13 existing spatial warnings).
  Final focused checks cover subsequent diagnostic/budget/selector refinements;
  evidence and limits are in [the benchmark guide](docs/BENCHMARKS.md).
  Fake endpoint tests are fixture evidence, not a real-model baseline.

# Benchmark contracts and task loading (2026-11-13, P1-B1, #86)

- Add strict typed benchmark task/check/result/metric contracts, including explicit
  fixture/real-model provenance, nullable unmeasured resources/tokens and refusal
  success requiring observed zero execution.
- Add bounded read-only YAML loading, exact definition hashes, stable task order,
  missing-local-data availability and rejection of unsafe paths/links, duplicate
  keys, aliases, excessive definitions and empty suites. No dataset bytes opened.
- Include one synthetic task/input and [developer validation](docs/BENCHMARKS.md).
  No runner/CLI/scorers, provider changes, new agents, authority or live-data access.
- Preserve compatibility history; classify the new L6 benchmark package and bind
  the policy baseline without adding import debt. Full suite: 2,878 passed (757.41 s;
  13 existing spatial warnings); 84 focused and strict layer/compatibility checks
  passed. Fixture evidence only, not a real-model benchmark.

# Phase 0 closeout (2026-11-13, P0-C1–C4, #84)

- Put labelled unavailable-record notices at the top of Saved records, before the
  saved-plan history, so rejected recipes remain discoverable without scrolling.
- Keep valid saved recipes/plans visible when individual stored records are malformed,
  unsafe or policy-rejected. Show bounded/redacted, non-actionable reasons in Saved
  records and Advanced; handle all-invalid lists without a 503. Bad approval/link
  evidence never becomes verified authority. Stored bytes and strict approval/run
  validation remain unchanged; no automatic repairs/deletions or new authority.
- Verify merged P0-C1 source cleanup and the adopted owner workspace. Remove seven
  empty old folders only; source-only verification passes. Verify PR #65 delivery
  and close #61–#64; #60 was already closed.
- Reconcile Phase 0 status, roadmap and handoff; archive the former status overview
  without losing history. P1 begins after owner closeout acceptance/merge; PA1/PA2
  remains owner data-only work. No Phase 1 feature or new agent is included.
- Full source-only/GitHub-environment suite: **2,827 passed** (769.57 s; 13 existing
  spatial warnings). Final inventory cases, frontend typecheck/build, strict layer/
  compatibility gates and isolated stable-ID browser/API acceptance passed. Owner
  inventory checks preserved all 74 file hashes (73 usable + one rejected record).
  These checks are fixture/read-only evidence, not a new model benchmark/live write.
  [Behavior, limits and acceptance](docs/P0_CLOSEOUT.md). Git integration remains manual.

# PR #83 source-only fixture paths (2026-11-13)

- Point declarative scaffolding and trusted adapter materialization tests to the
  canonical `examples/extension-lifecycle/skill-definitions` YAML files. Six tests
  still used root runtime copies removed by the closeout PR, causing CI failures.
- Canonical/deleted copies are byte-identical; preserve every assertion and the
  runtime cleanup. No production, authority, stored-record or migration changes.
- All six previously failing cases pass. Full `make test` from an exported tracked
  source tree with GitHub Actions/frontend-required flags: 2,820 passed (774.85 s;
  13 existing spatial warnings). Local config, records and private data excluded;
  no runtime copies restored or assertions weakened. Remote checks await owner push.

# PR #82 GitHub console snapshot follow-up (2026-11-12)

- Scope the help snapshot's renderer to its original 120-column, non-interactive
  console. Typer reads GitHub/forced-color environment variables at import time;
  CliRunner settings alone left GitHub formatting at 80 columns.
- Preserve all 165 historical help snapshots and application console behavior.
  Add a fresh-process regression with GitHub/color flags and a conflicting width.
- Full suite with GitHub Actions console/frontend-required flags: 2,820 passed
  (791.15 s; 13 existing spatial warnings). Focused CLI/HTTP checks: 17 passed locally
  and in the fresh-dependency container with GitHub flags. Earlier GIS/dependency/
  catalog fixes are passing in GitHub. No application or workspace changes.

# PR #82 CI dependency and GIS contract fixes (2026-11-12)

- Pin the verified CLI toolchain (Typer 0.27.0, Click 8.4.2, Rich 15.0.0) so fresh
  installs preserve the original command/parameter/help contracts.
- Fix only the HTTP extraction probe's installed-version metadata to its historical
  fixture. Keep all response fields/snapshots unchanged and production runtime
  inventory live; add a regression check for changed host versions and restoration.
- Give hardened GIS CI commands a private 16 MiB audit tmpfs owned by UID/GID 1000.
  Preserve non-root execution, disabled network, dropped capabilities, read-only
  filesystem/input and conversion planning without dataset output.
- Verified: all five actual GIS CI commands passed in a freshly built isolated image;
  16 CLI/HTTP checks passed both locally and in that image with fresh dependencies.
  Full offline suite: 2,819 passed (805.69 s; 13 existing spatial warnings).
  Frontend validation and strict layer/compatibility gates also passed. No owner
  environment, database or workspace migration; remote checks await the owner push.

# Recorded inspection quality reports (2026-11-11, P0 bug #81)

- Align report format selectors and download buttons by removing inherited select
  margins within export rows; preserve existing colors, sizing and narrow wrapping.
  Frontend validation and isolated browser geometry checks passed.
- Render existing missingness/types/cardinality advice for older metadata-only table
  runs; identify unperformed checks instead of returning an empty analytical report.
- Collect bounded basic distinct/repeated values, hash-based whole-row duplicates,
  candidate missing markers and numerical summaries during new complete inspections.
  Preserve CSV/native missingness, candidate roles and separate filtered denominators.
- Use shared recorded report projection for interface, CLI/terminal, MCP and MD/PDF;
  preserve original evidence/hashes and avoid download-time scans or model calls.
  No new operation schema, inferential method, authorization or agent role.
- [Limits and validation](docs/INSPECTION_QUALITY_REPORTS.md). Full fixture suite:
  2,816 passed (785.18 s; 13 existing spatial warnings); final 10 focused report
  checks, frontend validation, strict source gates and isolated browser/API/CLI/PTY
  passed. Synthetic 101,766-row/50-column scan retained all fields within 16 KB.
  Owner real-file report acceptance remains pending; no real-model or live-DB claim.

# R-series acceptance closeout preparation (2026-11-10)

- Record the owner's passed startup, read-only CSV inspection and refresh/reopen
  restoration checks, with evidence limited to the owner's report.
- Narrow remaining manual closure to Execution History and terminal continuity;
  keep fresh-file writing optional/untested and real workspace cutover separately
  pending approval. No additional R-series coding is planned unless a check finds a bug.
- Reconcile current status, roadmap, working-method Status and handoff with the
  [acceptance record](docs/R_SERIES_ACCEPTANCE.md#acceptance-record). Preserve the
  independent verification/environment notes; no installation, Git or runtime action.
- Documentation only; previous implementation tests remain recorded evidence.

# Owner workspace cutover preparation (2026-11-09, P0-2b)

- Record the real runtime inventory, read-only SQLite/lease checks, six blocking
  development-session links, proposed private state/backup paths and storage budget.
- Prepare preservation, stable-identity adoption, verified copy/archive and guarded
  recovery steps. A synthetic structural fixture passed the complete prelaunch sequence.
- Correct workspace guidance to reference implemented same-filesystem identity rebind.
  No application/test changes, actual backup, record move, live-service or Git action.
- [Reviewable plan](docs/OWNER_WORKSPACE_CUTOVER_PLAN.md). Actual cutover and owner
  manual interface acceptance remain pending. Earlier R11 gates are not new evidence
  of a real migration; full implementation tests were not repeated for this documentation.

# Native caller consolidation and compatibility retirement (2026-11-09, R11)

- Retire 290 obsolete adapters while preserving 117 documented public/schema/SDK
  boundaries and all 496 native implementation modules. Move maintained imports,
  launcher commands and new package entrypoints to their native owners.
- Preserve historical inventories, registry/validator IDs, schema/CLI/HTTP/MCP fixtures,
  generated SDK source and existing artifact/approval hashes. No new agent or authority.
- Add an exhaustive retirement partition and source/contract gate; reject adapter
  reintroduction, ordinary caller regressions and hidden implementations under old roots.
- Fix the analytical worker build context to include its minimal native code/contracts;
  verify the bundle under isolated standard-library Python. No new image/live service.
- Preserve candidate SDK overlay namespaces. Earlier adapter-only tests now distinguish
  removed paths from retained shared modules; functional and authority checks remain.
- [Scope and evidence](docs/R11_COMPATIBILITY.md); [combined owner acceptance](docs/R_SERIES_ACCEPTANCE.md).
  Final make test: 2,808 passed (859.92 s; 13 existing spatial warnings); frontend
  typecheck/build, strict layers/compatibility and stable-ID browser/API/CLI/terminal
  passed. Fifteen new R11 cases; all evidence is fixtures. Combined owner manual
  acceptance and real workspace cutover/Git remain separate.

# Opt-in local project identity (2026-11-09, P0-2b)

- Add a shared private UUID resolver and explicit offline `project-identity` CLI.
  Existing projects retain path ownership; reads initialize nothing.
- Preserve identity through verified filesystem renames and workspace state cutovers.
  Reject copied markers/directories, substituted state, foreign audit scopes and
  active owners. Retain all existing claim/event bytes and original audit provenance.
- Keep exact approval, session expiry, consumed claims and strict request-path scope.
  Preserve all 150 original CLI contracts/help snapshots and legacy container policy.
- Final make test: 2,796 passed (816.47 s; 13 existing spatial warnings); frontend
  typecheck/build, strict layers and both relocated legacy/stable-ID browser/API/CLI/
  terminal journeys passed. Twenty-five new identity cases use temporary fixtures.
- Owner real cutover is unperformed; final R11 remains. Cross-filesystem source copies
  and container alias provisioning remain future work. No agent/UI/dependency or
  autonomous authority added. [Commands, limits and evidence](docs/PROJECT_IDENTITY.md).

# Trusted action context and local services (2026-11-09, R12)

- Add immutable actor/run/budget contracts and local policy, clock, credential-broker,
  queue and action-audit interfaces. Explicit task boundaries preserve public schemas
  and existing exact approval; the broker issues nothing locally.
- Preserve pure history/catalog reads through bounded transient telemetry; bind server
  service profiles explicitly in HTTP threads and keep static CLI metadata read-only.
- Record processing/mutation actor/run/parent and immutable record references in a separate workspace
  SQLite audit, preserving old canonical records. Explicit event keys block duplicates
  after failure/restart; HTTP supports optional Idempotency-Key metadata.
- Buffer early HTTP responses until audit acknowledgement. Storage uncertainty cannot
  produce a success followed by a second error or falsely claim nothing executed.
- Preserve in-process worker context and existing safe cancellation. Add 35 contract
  cases; final MCP/context/security group passes 106 checks, recovery/parity 97.
  All 27 MCP ingress callbacks bind context/profile without changing tool schemas.
  MCP audit uses the existing writable trace mount; proposal-only CLI preserves read-only roots. Final make test: 2,771 passed (793.66 s; 13 existing spatial warnings);
  frontend/strict gate and final isolated browser/API/CLI/terminal pass. Owner manual
  acceptance deferred until all R-series work completes.
- No new agent, operation, UI, dependency or autonomous authority. P0-2b identity/owner
  cutover and final R11 remain separate. [Design and evidence](docs/EXECUTION_CONTEXT.md).

# Specialized storage contracts (2026-11-08, P0-5b)

- Route immutable approvals/evidence/Builder/release/Critic/PostGIS packages and JSON
  traces through shared create/read/publication ports; retain schemas, bytes and hashes.
- Separate exclusive claims and append-only histories from replaceable diagnostic
  snapshots. Validate event batches under a lock and keep duplicate attempt names
  consumed after uncertain storage. No automatic retry or new authority path.
- Move write-policy and successful-workflow SQL into closed local units with rollback,
  revision locking, immutable bindings/sources and scoped advisory annotations.
- Add independent concurrency, provider, failure and published-but-unbound approval
  tests. Final make test: 2,736 passed (750.12 s; 13 existing spatial warnings);
  frontend, strict layer gate and relocated fixture browser/API/CLI/terminal pass.
  Owner manual acceptance deferred until all R-series work is complete. Existing layouts need no migration or new dependency.
- Reconcile R9/R10 against delivered P0-3/P0-6; refine the DB driver's layer placement.
  R12, P0-2b and final R11 remain separate. [Contracts and evidence](docs/LEDGER_CONTRACTS.md).

# HTTP routers and transport composition (2026-11-08, R8)

- Separate the 2,365-line server into composition (172 lines), transport (84), explicit
  dispatch (103), error mapping (133) and ten focused routers (largest 198).
- Move 24 existing coordinator/helpers to six shared task-action owners and 16 request
  schemas/finite limits to contracts. Existing execution actions retain inline cache
  hydration and task-reference linking with the original state and failure scopes.
- Preserve 21 GET matching branches, 50 POST paths, statuses/headers/error payloads,
  origin/body guards, selected-model context, exact authority and public aliases.
  All 104 captured response cases, request schemas and original coordinator ASTs match.
- Focused API checks (146), boundary checks (76, including ten new cases) and strict
  layer gate pass. Final `make test`: 2,709 passed (713.38 s; 13 existing spatial warnings); frontend passed (6.06 s build,
  existing warning); isolated browser/API/CLI/terminal passed with zero page errors
  and one authorized temporary write. No new capability or UI change.
- Owner manual validation is deferred until the R series is complete. [Structure,
  evidence and combined acceptance](docs/HTTP_ROUTER_STRUCTURE.md).

# CLI command groups and preserved entrypoints (2026-11-08, R7)

- Extract the 7,463-line main CLI into 24 command/helper modules and eight small
  existing registrars under `apps/cli`. Composition is 142 lines; explicit registration
  is 290; largest command module is 783. Public command syntax remains unchanged.
- Preserve all 150 top-level commands, 165 help screens, option/default/type metadata
  and 110 original function bodies/signatures against a pre-edit snapshot. Keep
  installed/module entrypoints, named callback exports and old registrar imports.
- Retain shared task-action services, lazy bindings, optional dependency behavior,
  exact authority and recorded formats. Command groups do not import one another.
- Focused checks (47), existing CLI/Builder/workspace/action tests (227), strict layer
  gate and frontend validation pass. Final `make test`: 2,693 passed (730.42 s; 13 existing spatial warnings). Isolated
  browser/API/CLI/terminal checks pass with zero page errors and one temporary authorized
  write. Manual/real-model acceptance remains pending. [Structure, evidence and manual validation](docs/CLI_COMMAND_STRUCTURE.md).
  No new processing operation, agent, UI feature, dependency or live-service change.

# Native responsibility owners and layer moves (2026-11-07, R6)

- Separate existing shared policy, ledger and typed calculations/statistics from role
  generation/interpretation; move implementations under contracts, core, platform,
  data, workspaces, capabilities, agents, evolution and apps.
- Remove the remaining 26 upward dependencies and dynamic API import review. Strict
  layer checking now passes: 826 modules / 3,037 internal import occurrences, zero debt.
- Preserve historical imports with 391 source-bound compatibility adapters, including
  61 package roots; audit native owners, wrapper hashes and lower-layer callers.
  All 94 sampled public schema exports retain their exact contracts; existing test
  assertion ASTs remain unchanged. Saved/generated entrypoints and authority remain.
- Preserve CLI service-binding behavior and mixed recipe catalog compatibility at the
  task boundary. No new agent, operation, dependency, UI feature or runtime authority.
- Frontend validation, strict layer gate, Compose validation and the final relocated
  fixture browser/API/CLI/terminal journey pass. Final `make test`: 2,688 passed (728.54 s; 13 existing spatial warnings).
  Manual/real-model acceptance remains pending. [Evidence and post-R6 acceptance](docs/R6_COMPLETION_AND_ACCEPTANCE.md),
  including the R7 command-split handoff. Git/publication remain owner-managed.

# Trusted registry contracts and installed-package metadata (2026-11-06, R6b2)

- Share existing registry/package/source/text contracts and current metadata readers;
  keep package testing, installation and execution separate. Preserve two exact legacy
  aliases, public exports, schemas, fixed entrypoints, bytes, digests and authority.
- Update native imports in 50 files; remove seven dependencies, 33/33 -> 26/26, with
  no new debt or classification changes. Approval retains fresh reads and full policy.
- 149 existing integration cases and 98 boundary/intent cases (29 new) passed; all 22
  affected schemas and prior 12 public schemas match. Confirmed full make test: 2,673
  passed (716.81 s, 13 existing spatial warnings); frontend and relocated fixture
  browser/API/CLI/PTY passed with zero page errors. The interrupted first full run is
  not counted. Resumed boundary/layer: 47 passed (2.33 s); normal layer, 512 links/168
  fragments, roadmap size and whitespace pass; strict correctly rejects remaining debt. Broader R6b policy/ledger and R6c remain open; manual write check pending.

# Shared evidence collection and Critic record storage (2026-11-06, R6b slice)

- Give deterministic evidence collection and Critic record construction/storage shared
  owners; keep interpretation in the Critic role. Update native callers while preserving
  three exact compatibility aliases, formats, canonical hashes, limits and authority.
- Remove history/release dependencies on Critic implementation: 35/35 -> 33/33, without
  new debt or classification changes. No new agent, operation, UI or record migration.
- Focused checks: 120 passed (7.30 s), including 18 new boundary cases. All 12 public
  schemas and moved behavior match. Final make test: 2,644 passed (724.88 s, 13 existing
  spatial warnings); frontend and relocated fixture browser/API/CLI/PTY passed with zero
  page errors. Normal layer gate, 481 local links (161 fragments), roadmap size and
  whitespace pass; strict correctly rejects remaining debt.
- Broader R6b policy/ledger and overall R6 remain open; owner manual write acceptance
  remains pending.

# Shared execution controls and neutral contracts (2026-11-06, R6a)

- Move unchanged cancellation/progress controls to platform, graph/Critic schemas
  and four neutral Executor types to contracts. Preserve legacy module/class/context
  identities, validators, graph serialization and all 12 public JSON schemas.
- Keep the recipe-specific Executor result with its domain validators. Native import
  updates preserve generated/stored references; no new agent, operation, UI or authority.
- Reduce dependency debt 43/43 -> 35/35 without new debt or relaxed classifications.
  Record R6's remaining work as ordered bounded slices; R6 overall remains open.
- 30 existing, 37 primitive/layer (19 new) and 82 integration cases passed; frontend
  passed. Final make test: 2,626 passed (711.11 s, 13 existing spatial warnings).
  Isolated relocated fixture browser/API/CLI/PTY passed with zero page errors; check
  473 local links (160 fragments), roadmap size and whitespace. Manual write acceptance
  remains pending; R6 overall is still open.

# Shared task composition and CLI delegation (2026-11-06, R5)

- Separate non-executing plan validation/save, fixed spatial functions, snapshot
  archives and observation contracts from task controllers. Give role coordination
  trusted explicit conversation access, preserving locks, contexts and revision guards.
- Read reusable-method sources through completed-only, non-recovering snapshots;
  retain explicit run recovery, exact authority, saved bytes/hashes and legacy exports.
- Route 213 CLI service imports through 146 lazy shared exports; original command
  options, control flow, exit codes and output formatting remain. No new agent/tool/UI.
- Remove all ten direct R5 dependency pairs: 53/55 -> 43/43, with no new debt or
  classification changes. Remaining ownership/file/server work stays in the roadmap.
- Focused groups passed: 75 existing, 40 initial boundary/layer, 81 parity/authorization,
  178 CLI/parity/boundary cases; final CLI/intent 198 and corrected intent/boundary/layer
  69 passed. Final full make test: 2,607 passed (668.71 s, 13 existing spatial warnings).
  Frontend and final isolated fixture browser/API/CLI/PTY passed with zero page errors.
  Check 466 local links (160 fragments), roadmap size and whitespace.
  Owner manual write check remains pending; no live-service or real-record changes.

# Shared bounded data access and neutral contracts (2026-11-06, R4)

- Move the fixed reader/worker and finite spatial snapshot/rendering to sandbox;
  keep eligibility, authority, context and recorded-run checks in task actions.
- Share unchanged action/format/batch contracts, context redaction, root validation
  and outcome projection without merging distinct redaction profiles. Preserve
  compatibility identity, limits, saved bytes/hashes and API/CLI behavior.
- Remove all 12 direct R4 dependency pairs: 65/68 -> 53/55, without new debt or
  classification changes. Three mixed observer/role-type dependencies remain for R6.
- 73 focused cases (26 new) and 64 existing integration cases passed; frontend
  validation and isolated relocated fixture browser/API/CLI/PTY passed with zero page
  errors. Full make test: 2,581 passed (735.04 s, 13 existing spatial warnings);
  446 local links (152 fragments), roadmap size and whitespace checks pass.
  Owner manual validation remains deferred; no live services or records changed.

# Shared metadata boundary and neutral plan contracts (2026-11-05, R3)

- Move metadata transactions/identity/bounded JSON mechanics into storage for five
  lower-level clients; keep memory/provenance/revision rules in task actions.
- Move unchanged plan DTOs and shared error identity into neutral contracts, retaining
  compatibility exports, parser behavior, canonical hashes and exact execution policy.
- Reduce upward dependencies 75/87 -> 65/68 without new debt. No database schema,
  runtime feature, agent, real-record migration or live-service change.
- Focused storage/layer checks: 77 passed (3.73 s); task/model/diagnostic/mode checks:
  76 passed (16.96 s). Full make test: 2,555 passed (708.70 s, 13 existing spatial
  warnings). Frontend validation and isolated relocated fixture browser/API/CLI/PTY
  passed with zero page errors. Check 439 local links including 152 fragments; owner
  manual validation deferred to a combined later journey.

# Platform configuration and neutral settings (2026-11-05, R2)

- Centralize trusted layout/environment snapshots with lazy typed tool, model,
  internal-client and replay views. Move shared settings out of transport packages
  and tool-result schemas into contracts, retaining five identity-preserving aliases.
- Preserve legacy defaults/root inputs, explicit environment isolation, request-local
  model/reasoning overrides, generated-code strings and exact execution authority.
- Reduce the dependency baseline from 109/128 to 75/87 pairs/occurrences without
  accepting new upward imports. Personal only; project-ID migration/server seams remain.
- 87 focused and 116 boundary checks, frontend validation and two fixture browser
  journeys passed; full make test: 2,529 passed (678.41 s, 13 existing spatial warnings).
  Validate 249 documentation links/anchors. No live database/model acceptance.

# Static dependency baseline and P0/R inventory (2026-11-05, R1)

- Add a non-importing AST layer checker, explicit current-path policy and per-dependency
  baseline with counts/reasons/follow-ups. New/increased or stale debt fails tests.
- Include relative, function-local, conditional and common literal dynamic imports;
  bind non-literal import reviews to source text. Compatibility aliases remain visible.
- Expose a strict zero-debt exit check and reconcile remaining P0-2b/P0-5b/R work.
  No package move, runtime/agent/UI/authority change or real workspace migration.
- Focused layer/import checks: 23 passed (4.69 s); full make test: 2,501 passed
  (722.32 s, 13 existing spatial warnings). Normal baseline passes; strict mode correctly
  rejects current debt. Validate 255 documentation links/anchors and roadmap size.

# CI test timeout and timing diagnostics (2026-11-05)

- Increase the offline-test job budget from 15 to 30 minutes after PR #65 reached
  98% before GitHub cancelled it at the job deadline. The same commit's push run passed.
- Print the 20 slowest pytest durations to support measured optimization. Keep test
  selection, assertions, frontend validation and permissions unchanged.
- Validate YAML/shell syntax and the exact workflow diff; 12 focused tests passed
  with duration reporting (2.69 s). Changed CI configuration awaits the owner's push.

# Active roadmap and preserved history (2026-11-05, P0-7)

- Replace the incremental roadmap with current phase dependencies, retained requirements
  and open decision links; preserve the complete earlier wording/order in a labelled
  snapshot with rebased links and a section index.
- Clarify documentation ownership and superseded checklist/checkpoint instructions.
  No runtime context-loading, agent, data or UI behavior changes; Phase 0 remains open.
- Verify original-byte/hash preservation, active size below 15 KB, 545 local links
  and 151 fragments. Twelve context checks passed (1.02 s); full make test: 2,483
  passed (682.93 s, 13 existing spatial warnings). No frontend/browser rerun for this
  documentation-only task. Existing historical CHECKPOINT24 content anomaly recorded.

# Frontend workspaces and shared state (2026-11-04, P0-6)

- Split App into composition, workspace views/controllers, local state, projections
  and effects. Use a provider-owned React store without another dependency.
- Preserve layout/navigation, storage keys, graph gestures, restoration and exact
  backend authorization. Batch coupled UI changes and share selected-chat identity.
- Add store/ownership checks; type/build and four isolated browser journeys passed
  with zero page errors. Full make test: 2,483 passed (938.96 s, 13 existing spatial
  warnings). Fixture evidence only;
  no new agent, operation, Guided mode or live database/model acceptance.

# Storage repository interfaces (2026-11-04, P0-5)

- Separate operational metadata SQL and run/plan file access from shared task actions
  through local repository/unit-of-work contracts. Preserve formats, IDs and hashes.
- Retain write transactions/revision checks and add coherent read snapshots; keep
  submission claims, history atomicity, raw legacy compatibility and authority boundaries.
- Add rollback, concurrency, provider/worker, filesystem and format-compatibility
  fixtures. Final make test: 2,480 passed (732.26 s, 13 existing spatial warnings);
  frontend validation and relocated fixture browser/API/CLI/PTY passed with zero page
  errors. No new database, dependency, agent, UI or automatic migration; no live
  model/database acceptance is claimed.

# Shared task actions (2026-11-03, P0-4)

- Move connected conversation/submission, workflow review/authorization, durable run
  and recorded-result services into a shared backend package used by API/CLI/chat/MCP.
- Extract saved-plan/approval contracts and exact dispatch/progress from the HTTP
  server; retain legacy import aliases, schemas, hashes, commands and authority checks.
- Add cross-transport, legacy/relocated-workspace and import-boundary regressions.
  Final make test: 2,447 passed (688.52 s, 13 existing spatial warnings); frontend
  validation and relocated fixture browser/API/CLI/PTY passed with zero page errors.
  Fixture results do not establish local-model/live DB quality.

# Shared PostGIS promotion/rollback lifecycle (2026-11-03, P0-3)

- Share exact decision checks, fixed serializable relation changes, independent reader
  lifetime and seven immutable record stores behind existing public facades.
- Preserve CLI formats, schemas, canonical JSON bytes and historical artifact hashes.
  Derive package names and returned metadata from the same validated detached snapshot.
- Record one attempt per exact decision with an append-only stage journal. Distinguish
  confirmed rollback, uncertain commit and cleanup failures; never repeat writes automatically.
- Reject timezone-ambiguous or future authority; preserve readable historical records.
- Add complete stateful-fixture round-trip, replay, relocation, concurrency and fault
  checks: 2,419 backend tests passed (672.35 s, 13 existing spatial warnings), 193
  focused checks passed, frontend/Compose validation and relocated fixture browser/API/
  CLI/PTY passed with zero page errors. No live PostGIS/model acceptance is claimed.

# Unified runtime workspace and offline cutover (2026-11-03, P0-2)

- Complete resolver adoption for reviewed reasoning, Builder/skill lifecycle artifacts,
  database evidence, replay exports, successful-workflow indexes and analytical artifacts.
  Share CLI defaults while preserving explicit roots and old unconfigured defaults.
- Add offline migration preview, verified SQLite/artifact copy, project ownership binding,
  atomic configuration cutover, optional non-deleting legacy archival, verification and
  rollback that rejects new state, including committed SQLite WAL records.
- Preserve source project identity for relocated export policy. Keep review-inventory
  unsafe-folder diagnostics and explicit missing-migration errors distinct.
- Configure Compose host runtime mounts through the workspace location without widening
  mount access; retain terminal log streaming and report resolved launcher state location.
- Keep canonical Builder/raster examples under examples/extension-lifecycle; old copies
  remain compatible and are preserved by migration. No real records or services moved.
- Verified: 2,388 backend tests passed (666.49 s, 13 existing spatial warnings), frontend
  validation, Compose config, shell syntax and relocated fixture browser/API/CLI/PTY
  passed with zero page errors. Temporary cutover proves source-only exit and chat/run
  restoration; no live-model/database acceptance or real checkout migration is claimed.
- Stabilize the report storage fixture's clock after an observed host wall-clock reversal;
  production evidence timestamp validation remains strict.

# Workspace discovery and reusable catalogs (2026-11-03, P0-2 partial)

- Resolve saved scans, installed operation manifests and registered reusable recipes
  through the shared workspace for API/CLI/Planner/execution consumers.
- Preserve snapshot/package/recipe hashes, operation fingerprints and builtin source
  recipes. Scanning or registration grants no execution authority or dependency install.
- Add temporary relocation, offline-copy, integrity, no-create and approval-boundary
  coverage: 91 focused backend tests passed (11 new, 40.17 s). No real state moved;
  full/frontend/manual acceptance deferred by the owner.

# Workspace report and review lifecycle (2026-11-03, P0-2 partial)

- Resolve reports, traces, Critic records, operational history and local release-evidence
  packages through the workspace, preserving logical references and immutable hashes.
- Share default report/trace roots across execution boundaries and resolve task-history
  artifact links; explicit custom roots remain explicit.
- Verify temporary CSV → evidence → fixture Critic → local package and offline copies.
  Changed source reports invalidate current-source links; packaged copies verify separately.
- Extend legacy test isolation to project ownership as well as policy paths.
- Verified: 2,357 backend tests (661.64 s, 13 existing spatial warnings), frontend
  validation and relocated fixture browser/API/CLI/PTY passed with zero page errors.
  Nine new lifecycle tests and 97 focused checks pass. No real publication or state migration.

# Workspace write sessions and task history (2026-11-03, P0-2 partial)

- Resolve the write-policy database/session lease and governed task-event history through
  the workspace, preserving default paths, hashes and API/CLI behavior.
- Keep host-local project ownership independent of state location. Reject live storage
  changes, competing owners and active legacy leases; restart revokes prior authority.
- Recheck relocated history for context/intent review without rewriting old events or
  treating history as execution authority. Real storage migration remains unfinished.
- Verified: 2,348 backend tests (672.94 s, 13 existing spatial warnings), 52 focused
  checks, frontend validation and relocated fixture browser/API/CLI/PTY passed with zero
  page errors. No live data/model/Git mutations.

# Workspace authority and evidence paths (2026-11-03, P0-2 partial)

- Resolve approvals, workflow recipes, recipe results/evidence, execution progress and
  inspection records through the workspace. Preserve explicit low-level root overrides.
- Keep logical artifact references stable across persistence, task history, Critic traces,
  Snakemake source checks and release component readers. Move no real records.
- Bind configured relocated approvals to the source project's write session; retain
  rejection of unrelated approval directories and stale/expired authority.
- Preserve PostgreSQL one-attempt receipts under relocated recipe-runs; no automatic retry.
- Verified: 2,338 backend tests (650.45 s, 13 existing spatial warnings), interface
  validation and relocated fixture browser/API/CLI/PTY passed with zero page errors.
  Other lifecycle stores and offline verified migration remain pending. See WORKSPACE_STORAGE.md.

# Clarification response compatibility (2026-11-03)

- Return required context diagnostics for inspection filename questions so the frontend
  displays them. Complete older clarification responses on read without rewriting or replay.
- Recognize equivalent explicit read-only do/run/perform inspection on/of file wording
  through the shared normalizer; preserve full-request matching and authority boundaries.
- Verified: 106 focused tests; full suite 2,327 passed (621.88 s, 13 existing spatial
  warnings); interface validation and isolated fixture browser/API/CLI/PTY passed.
  Browser checks assert the question renders without parsing errors before/after refresh.
  No live model or database acceptance claimed.

# Task-local inspection and format compatibility (2026-11-02)

- Resolve bounded metadata follow-ups against active workflow inputs; ask for a source
  when absent/ambiguous, preserving the current workflow and avoiding cross-chat lookup.
- Share inspector format qualification across catalog, planning/source routing, plan and
  recipe policy and recipe dispatch. Reject incompatible inspectors before reader dispatch.
- Narrow model schemas/decoding without changing stored capability lists or authority.
- Preserve historical failed plans and run records. Explicit metadata follow-ups may create
  new independently checked proposals, never silent edits or automatic write retries.
- Verified: 2,317 tests passed (693.78 s), interface validation and relocated fixture
  browser/API/CLI/PTY passed. No live model/data/database acceptance claimed.
- Scope and validation: docs/INSPECTION_SOURCE_COMPATIBILITY.md.

# Workspace chat, plan and history paths (2026-11-02, P0-2 partial)

- Adopt the shared workspace resolver for chat JSON, saved plans and durable run history,
  including scoped lookup, receipt reopening, recovery and successful-method readers.
- Pass project identity explicitly; interrupted-run recovery finds partial outputs under
  source data/output rather than assuming record parents identify the source project.
- Preserve legacy defaults, immutable artifacts/digests and exact write authorization.
  Missing relocated stores with legacy records fail closed instead of hiding history.
- Verified: 2,295 tests passed (562.44 s), interface validation and isolated relocated-
  workspace browser/API/CLI/PTY passed with zero page errors.
- No real records moved. Authority/evidence roots and offline verified migration remain
  pending. See docs/WORKSPACE_STORAGE.md; existing users need no storage configuration.

# Read-only inspection wording (2026-11-02)

- Recognize “Run a new read-only inspection of sample_orders.csv” consistently in
  exact planning, narrow schema selection and source binding, avoiding the general
  12-operation model prompt for this complete metadata request.
- Preserve original text and full-request matching; added actions remain outside the
  exact route. Existing read-only send policy, safe paths and no-replay guards remain.
- Critic review is separate; this change avoids planning inference, not all model calls.
- Verified: 2,287 tests passed (538.25 s), interface validation and isolated fixture
  browser/API/CLI/PTY passed using the exact user wording.
- Scope and validation: docs/REQUEST_DIAGNOSTICS.md.

# Execution and Critic-review diagnostics (2026-11-02)

- Scope executor execution and standalone Critic outcome review separately; link model
  calls to run IDs and display execution and review outcomes independently.
- Preserve successful results when review times out; retain and explain legacy labels.
- Add project-persistent standalone review timeout (5–180 s, default 15), request-pinned
  and revision checked in Model service settings. No automatic retries or authority changes.
- Planning and coordinated task-report budgets remain separate. See REQUEST_DIAGNOSTICS.md.
- Verified: 2,275 tests passed (531.45 s), interface validation and isolated fixture
  browser/API/CLI/PTY passed. No real-model or live-DB acceptance claimed.

# Workspace storage foundation (2026-11-02, P0-2 partial)

- Add a project-bound runtime path resolver and route shared planning SQLite through it.
- Preserve existing locations by default; reject unsafe configuration and missing copied
  planning state instead of silently opening empty history. Reads create no state.
- Map remaining stores and migration dependencies. Real-project migration, other stores,
  shared task actions and repository-root cleanup remain pending. No live records moved.
- Verification: 2,269 tests passed (537.38 s); interface validation and isolated
  fixture browser/API/CLI/terminal journey passed. No real-model or live-DB run.
- See [storage map and limits](docs/WORKSPACE_STORAGE.md).

# Structure cleanup, phase 0 part 1 (2026-11-01)

- Group the 11 `postgis_*` packages under `geoagent_harness.postgis` (`inspection`,
  `comparison`, `change_assessment`, `promotion.{plan,approval,execution,verification}`,
  `rollback.{plan,approval,execution,verification}`) and the two `geoserver_*` packages
  under `geoagent_harness.geoserver` (`inspection`, `publication`). Behaviour, schema IDs,
  stored records and digests are unchanged; only Python import paths moved. Old import
  paths such as `geoagent_harness.postgis_inspection` no longer exist.
- Move the 116 `docs/CHECKPOINT*.md` records to `docs/development/checkpoints/` and
  rewrite repository links to them.
- Move the checkpoint history below the marker in `context/CURRENT_STATUS.md` to
  `docs/development/STATUS_HISTORY.md`. The file was 11 bytes under the 128,000-byte
  context-file limit; the model-visible overview is unchanged apart from link paths.
- Add `scripts/real_data_tests/` with a full-file diabetes pipeline test that drives the
  running app and the reusable PostGIS container (first run passed 9/9 checks on 101,766 rows).
- Add `AGENTS.md`/`CLAUDE.md` and `docs/product-direction/` (vision, editions and interfaces,
  autonomous platform design). Design only.

# Inspection-led analysis goals and report metric coverage (2026-10-30)

- Add typed Planner advice over recorded inspection fields/source hashes, persisted per chat.
- Show concise goal cards with prerequisites, metrics and capability gaps; supported goals
  continue through normal planning without automatic execution or authorization.
- Reject numeric inference on identifiers/codes and expose statistical row limits.
- Add measured/not-calculated statistical coverage to new readiness reports. Classification
  evaluation, categorical hypothesis tests and causal analysis remain unavailable.
- Verification: 2,254 backend tests passed, interface validation and isolated browser/API/CLI/PTY
  passed; actual local-model advice passed in one 67.6-second call. Scientific review and
  broader real-data acceptance remain open.
- See [acceptance and limitations](docs/ANALYSIS_GOALS_AND_REPORT_COVERAGE.md).

# Project reasoning settings and report planning contracts (2026-10-30)

- Add persistent, revision-checked reasoning selection to Model service Settings and
  backend request context; new requests apply it without environment edits or restart.
  Active requests remain pinned. Shared-client payload and Settings persistence tested.
- Separate derived analytical report views from legacy PostGIS evidence-file steps.
  Ordinary table reports focus on inspection, exclude unrequested generate_report in
  decoding and reject it in backend coverage before the bounded correction.
- Bind missing task identity for explicitly requested legacy evidence steps before
  review; preserve PostGIS validation and normal exact write authorization.
- Keep background workflow telemetry independent of inherited submission contexts.
- Verification: 2,248 tests, interface validation and isolated browser/API/CLI/PTY passed.
- Actual model produced a read-only inspection/report proposal after one correction;
  broad role-mode/model reliability remains an open gate. No live DB or Git changes.

# Inspection routing and failure diagnostics access (2026-10-30)

- Recognize numerical-summary wording without stripping typed analysis fields; route
  eligible one-inspector requests, including metadata-only requests, through the
  existing focused instruction profile rather than general planning instructions.
- Put View request diagnostics in the failure message; open/scroll the bounded
  disclosure and make the Planner panel scroll instead of clipping controls.
- Display the sent reasoning setting separately from provider defaults. No model
  setting, timeout retry, validation rule or execution authority is silently changed.
- Actual timeout evidence showed ~211 MiB API RSS and at least ~3.49 GiB available
  system RAM; model/GPU memory remains unmeasured. RAM exhaustion is not established.
- Matched focused-prompt test: provider-default reasoning timed out at 120.1 s;
  explicit none returned a valid proposal in 38.6 s with the same 1,024-token cap.
  Verification: 2,244 tests, interface validation and isolated browser/CLI/PTY passed.
- [Scope and recorded acceptance](docs/REQUEST_DIAGNOSTICS.md).

# Durable request telemetry and actionable failures (2026-10-29)

- Persist content-free submission/model-call records before dispatch and after success,
  timeout, invalid replies or policy failures. Retain safe categories across refresh;
  distinguish advisory revision requests from deterministic operation rejection.
- Add bounded per-chat SQLite storage, process-interruption detection, nested-chat
  isolation, reported token usage and sampled API RSS/CPU/system available memory.
  Worker/model/GPU memory stays unknown; raw prompts/replies/data/secrets are excluded.
- Add collapsible Planner diagnostics, sanitized JSON export, terminal `/diagnostics`
  and CLI/API parity. Failed first chats remain discoverable without copying prompts.
- Give advisory reviews up to 60 seconds within existing model/coordinator limits;
  no extra attempt, automatic timeout retry, write authority or accepted invalid plan.
  Full-source inspection planning reproduction passed; Single-mode workflow reliability
  remains open after a separate failed bounded-correction experiment.
- [Scope, evidence and manual validation](docs/REQUEST_DIAGNOSTICS.md).

# Full-source preparation, PostgreSQL preflight and handoff (2026-10-29)

- Qualify bounded streaming selection/filter/null handling/codebook decoding/export
  and aggregation from validated CSV ancestors; retain existing dataframe limits.
- Bind eligible streaming strategies before review, preserve explicit false, and
  validate source identity/complete outputs before create-only publication.
- Register read-only PostgreSQL mapping preflight across Planner/MCP/CLI; add explicit
  per-column null policies and repeat full mapping checks before import transactions.
- Record mapping digest/executed typed CREATE; preserve bounded schema facts in saved
  runs before trimming preview rows. Add analytical/technical saved reports with
  frontend Markdown/PDF, CLI/terminal and MCP access without execution replay.
- Extend full-source disposable database acceptance and JSON/PDF browser coverage.
  Real-model Single/Three selection passed; advisory reviews timed out. F5 remains
  partial; this is not one-shot arbitrary workflow/model certification.
- Verification: 2,230 tests passed, interface validation and isolated JSON/PDF/browser/
  CLI/PTY journeys passed; full-source saved-run roundtrip matched every projected
  record in disposable PostgreSQL. Original files and live services unchanged.
- [Current scope and manual acceptance](docs/FULL_DATA_WORKFLOW_ACCEPTANCE.md).

# Readiness assessment and full-data reporting (2026-10-29)

- Documentation only: record the dependency-ordered full-data preparation, schema
  preflight, PostgreSQL round trip, analytical/technical handoff and agent-mode acceptance
  plan, including skill/service ownership and measurable gates. No future capability
  is marked implemented by this planning record.

- Timeout follow-up: focus single-inspector quality planning on concise relevant rules,
  retain typed schemas/governance, expose the instruction profile in failure diagnostics,
  and verify one-call timeout preservation. Actual Ollama latency remains unmeasured.

- Compose typed source-bound readiness evidence from existing analytical/profile results,
  preserving unknown checks, missing policies, mapping coverage and complete group bases.
- Add Outcome Report using existing styling and Markdown/PDF export; share evidence via
  CLI/MCP, CLI --report and saved terminal /report without execution replay.
- Reuse statistical tables/figures when they fit; declare omissions and retain original
  results. Share pure group-percentage calculation with interactive views.
- Update existing Planner/Critic/statistical skill guidance and review evidence; block
  silent neighbouring-sample substitution in the bounded exploration loop.
- Reconcile full-file calculations independently; real-model/user and full database
  acceptance remain separate. No new agent, write authority or dependency installation.

# Shared table-source consolidation (2026-10-29)

- Replace duplicated CSV/record inspection assembly with typed bounded batches and one
  consumer for counts, preview, analysis, guidance and source evidence.
- Centralize trusted reader capabilities across registry, relevant Planner metadata and
  policy; add read-only MCP list_operation_contracts discovery.
- Add validated table-source-v1 evidence without expanding the v1 digest formula or rewriting old
  snapshots; normalize default percentile labels across direct/CLI/MCP validation.
- Add unrelated cross-format/entry-point regression cases; broader consolidation and
  manual acceptance remain open. No unrestricted library execution or authority added.

# Statistical figures and common table readers (2026-10-29)

- Add recorded grouped-mean figures, selectable correlation heatmaps and local PDF
  figures; keep numerical tables and adjacent advisory agent assessment distinct.
- Extend the stable table inspection operation with bounded XLSX and flat JSON/JSONL/
  NDJSON readers, typed source selection, original hashes and explicit native-preview/
  string-analysis semantics. No formula evaluation or permanent CSV conversion.
- Share CLI/MCP/Planner contracts; preserve selected source table during result reads,
  keep CSV transforms restricted and new-format execution separate from sending.
- Declare XLSX dependencies and synthetic examples; prior/current manual acceptance pending.

# Analytical recommendations and review evidence (2026-10-28)

- Extend recorded advice with supported analysis opportunities and next-analysis Planner
  questions that preserve the workflow; update existing statistical skill and role guidance.
- Add optional statistical question, report definition/computed-finding sections and
  bounded source/specification/group/missingness evidence for Critic review.
- Verify actual local-model advice/grouped/Pearson proposals on temporary synthetic data,
  plus question/report/PDF/terminal history browser acceptance. No new agent or authority.

# Inspection-to-analysis starters (2026-10-28)

- Prepare an explicit descriptive-analysis request from initial inspection, with a
  numerical field and optional group selection; preserve separate Planner review/Execute.
- Reuse typed statistical contracts and recorded reports through existing services;
  exclude incomplete/ambiguous measurements from this shortcut without imputing values.
- Reconcile the real sample's complete and age-group means, plus unrelated fixture
  statistics, CLI/MCP results, browser request/Execute/report and terminal history.

# Initial statistical field guidance and Summary rows (2026-10-28)

- Fix vertically squeezed Summary/Regression labels with scoped responsive rows.
- Add bounded full-scan candidate field guidance to initial CSV inspection and reuse
  comprehensive profiling rules; keep identifiers, codes and missingness cautions explicit.
- Show candidate families in Outcome Overview and prepare an optional Planner question;
  advice-only responses preserve the workflow and never dispatch inspection/statistics.
- Register read-only MCP recommend_table_fields, CLI table-guidance and terminal
  /guidance; preserve source hashes, output budgets, old snapshots and worker isolation.

# Statistics pages, PDF reports and covariance matrices (2026-10-28)

- Use page-style statistical navigation, larger typography and readable diagnostic
  facts; match existing result/material controls and remove inherited report-card styling.
- Offer Markdown/PDF downloads from the same recorded report, with locally bundled
  lazy PDF code/fonts, pagination and wide-table continuation. No upload or new execution.
- Produce structured source/scope, descriptive/percentile, missingness, matrix, model,
  inference and runtime tables; preserve historical reports and exact filter evidence.
- Add labeled covariance matrices through the existing workflow/Planner/MCP/CLI family,
  with explicit ddof and complete-case bounds, independent numerical checks and PDF parsing.

# Exact-scope saved-run recovery (2026-10-27)

- Recover runs by conversation and plan before global inventory display limits; reuse
  the scoped read in frontend restoration and terminal `/run` without a known run ID.
- Reconnect polling for active restored runs and retain matching evidence on failed
  refresh, with visible status. No execution retry or authority restoration.
- Fix assistance receipt JSON persistence and cached rereading. Test unrelated-receipt
  saturation, scope isolation, read-only recovery, failure retention and timeout history.

# Adjustable grouped charts, 3D columns and execution-state clarity (2026-10-27)

- Restore a larger Comfortable default with Compact/Large presets, retaining proper
  percentage denominators and shared grouped rendering.
- Add optional SVG-projected two-field 3D columns with rotation/elevation, keyboard/
  click facts and unchanged recorded values; no plotting dependency added.
- Explain disabled header Execute states and distinguish proposal restoration from
  execution. Add restore-before-execute/history-state browser acceptance; no authority change.

# Applied result names and grouped percentage charts (2026-10-27)

- Bind displayed table/group titles to applied fields; distinguish draft selections.
- Share grouped-chart presentation across ordinary/session outcomes, including exact
  record-count percentage bases, 0–100% percentage axes and a compact chart area.
- Start the T01 ownership/Builder audit with concrete paths and compatibility gaps;
  retain existing statistical measures and separate execution boundaries.

# Age-by-gender cross-tab in CSV inspection Outcome (2026-10-27)

- Connect the shared cross-tab renderer to ordinary executed CSV grouping, which
  previously displayed a flat list; label Explore as Groups with row/column controls.
- Preserve detailed numeric/distinct measures, charts and recorded two-field groups.
- Exercise actual real-sample cell reconciliation, full-file totals, percentages and
  axis swapping in isolated browser journeys; no live database or input changes.

# Statistical, format and deployment requirements — documentation only (2026-10-27)

- Record broader descriptive/inferential/modeling reports, qualified causal analysis,
  multi-format source adapters and measurable acceptance targets.
- Clarify Builder role versus lifecycle services, reuse existing generation foundations,
  and require scoped memory/knowledge readiness before autonomous Linux deployment.
- No runtime capability, dependency installation or remote-service operation added.

# Analytical inspection prompt scope (2026-10-27)

- Focus explicit read-only CSV profiling on its inspector schema instead of unrelated
  writer schemas; retain full-file analysis options and existing execution boundaries.
- Preserve broader mixed-action/current-workflow scope and add actual-request timeout
  regression. No silent retries or claim that prompt reduction resolves model latency.

# Manual task agent modes (2026-10-26)

- Add per-chat single/three mode selection, bounded sequential role contexts,
  work-order preflight and recorded outcome review over shared execution services.
- Bind the captured mode to the owning chat's review; preserve write authorization,
  deterministic validation, failure evidence and existing unset-mode behavior.
- Add saved task reports, text/JSON downloads, truthful effort metrics and terminal
  mode/report controls; reads never silently repeat model calls or execution.
- Validate both modes with real sample rows in disposable PostgreSQL and isolated
  browser journeys. Real-model quality and automatic routing remain unproven.

# Real diabetes preparation and acceptance (2026-10-26)

- Add authorized decode_csv_codes for supplied sectioned codebooks, with unknown-code
  policy, preserved raw codes/encounters, mapping coverage and independent label checks.
- Retain table identities/counts/coverage by shortening saved row previews before
  replacing an oversized outcome with an omission notice.
- Add independent CSV reference, six-operation real-sample database round trip and
  actual frontend preparation/authorization/history acceptance; originals stay unchanged.
- Document exact frontend requests/results and first-5,000 sample bias, including
  entirely unavailable payer codes. Separate real-model planning from adapter evidence.

# Governed PostgreSQL workflow operations (2026-10-26)

- Add typed discover/inspect, create-only CSV import/export and exact-key soft
  delete/restore operations through the registry, Planner, graph and recipe services.
- Display configured destinations, effects, snapshot conditions and expandable exact
  arguments in the existing authorization panel. Add read-only MCP/CLI access.
- Verify source/table identities, explicit type/null mappings, atomic database writes,
  semantic export values and one-attempt authority claims; retain failure receipts.
- Persist database snapshot evidence alongside file artifacts without changing legacy
  empty-field serialization. Keep PostgreSQL schemas out of unrelated CSV prompts.
- Exercise readiness inspection/codebook preparation and authorized round trips in a
  disposable PostgreSQL container; preserve existing PostGIS/live-service boundaries.

# Two-variable cross-tab tables (2026-10-26)

- Render saved two-field groups as rows × columns in Outcome and terminal, with
  counts, row/column/overall percentages, complete totals and axis swapping.
- Bound displayed categories without truncating denominator populations; preserve
  missing categories and distinguish zero counts from undefined percentages.
- Add terminal `/crosstab` display commands and a two-field `/columns` grouping alias.
- Preserve the real-data preparation/report/database-round-trip sequence in the
  handoff; PostgreSQL tabular import/export remains planned, not delivered here.

# Main Outcome page and detailed field inspection (2026-10-26)

- Use the graph area for Outcome with explicit Flow graph return and visible frontend
  workflow-history access; preserve analytical field/tab selection when switching pages.
- Add searchable individual field details, category/band frequencies and percentages,
  appropriate numerical summaries and missingness/definition information.
- Improve terminal field details and text charts; add saved grouped-percentage charts,
  chart discovery and F5 access without model calls or source rereads.
- Record the requested Target | Requirement | Functions/ability to add | Expected outcome
  matrix for the next realistic science/engineering workflow.

# Persistent terminal workspace and chat workflow history (2026-10-25)

- Add `./actioncharter` and an installable console entry, full-screen and persistent plain
  modes, shared chats/results/groups/history and explicit governed operator controls.
- Atomically retain immutable chat-scoped workflow/analysis/view snapshots with content
  deduplication and digest checks; link existing owned durable execution attempts.
- Add frontend historical graphs/Outcomes and separate validated Continue action; preserve
  current work and restore a new draft without copying execution authority.
- Test frontend/terminal continuity, real PTY operation, snapshots, isolation and recovery.

# Interactive selected-column and grouped outcomes (2026-10-25)

- Add explicit source-bound Table/Groups calculations, one/two selected fields, all-row
  counts and percentages with overall/within-first-group denominators.
- Share recorded group tables/charts, clickable count/percentage/denominator details,
  selected-column pages and saved restoration across Outcome, CLI and typed MCP.
- Preserve earlier results on failure/source changes; no model call or write authority.
- Verify exact full/sample diabetes counts and percentages independently in Docker.

# Shared frontend/CLI chats and readable saved results (2026-10-25)

- Add loopback-API `chat list/show/send/receipt/result` commands, revision checks and
  uncertainty recovery without automatic retry or workflow authorization/dispatch.
- Read saved Overview/Columns/Table/Chart/Groups/Checks facts with human or JSON output;
  terminal charts use recorded full-file distributions and views do not rescan.
- Add protected frontend saved-chat refresh preserving unsent drafts, and match analytical
  field/chart selectors to existing result controls. Document scope and follow-up analysis.

# Comprehensive inspection / isolated worker (2026-10-25)

- Add all-field observed types, candidate roles, appropriate full-file numeric statistics,
  bounded exact distributions/distinct counts, codebook coverage and explicit unavailable states.
- Share typed `profile_dataset` across MCP, CLI and the analytical loop; retain specialized
  duplicate checks. Keep raw previews out of the model's compact evidence.
- Run comprehensive calculations in fixed non-root read-only Docker jobs, with selected-file
  snapshots, no network/secrets, quotas, cancellation cleanup and verified report artifacts.
- Lay out analytical graphs left to right; open resizable tabbed Outcome with all-field
  selection, interactive full-source distributions, preview tables and runtime/source checks.
- Prove boundaries with actual Docker probes; independently compare full/sample diabetes
  statistics. Preserve original data, authority boundaries, plans and chat scope.
- Document setup, validation, remaining limitations and Docker/MicroVM distinction.

# Integrated real-data frontend scope — design only (2026-10-25)

- Record comprehensive inspection/calculations, analytical role, typed tools, graph,
  interactive Outcome and Executor-managed Docker workers as one acceptance target.
- Clarify Docker scope, dependency order and deferred statistical/MicroVM/group-agent
  work; supersede standalone infrastructure-only next-step summaries without deleting history.
- Documentation only; no runtime, data, container, dependency or Git operations.

# Executor sandbox and comprehensive inspection — design only (2026-10-25)

- Record before/after execution structure, Executor ownership of isolated workers,
  job/artifact contracts, Docker-first pilot and evidence needed to prove boundaries.
- Preserve automatic numerical/category/identifier profiling, interactive Outcome and
  left-to-right graph requirements, linked to the full data-science task.
- No runtime/frontend changes, container builds/startup, dataset operations or tests.

# Analytical graph and inspector — 2026-10-25

- Project saved analytical inputs/actions/findings into the read-only graph and timeline;
  show source, strategy, coverage, statistics and errors in the existing information panel.
- Restore chat-specific analytical views without replay and preserve selectable plans;
  disable Execute/Authorize for analytical evidence views and guard startup scope races.
- Fix analytical-message provenance and narrowly project affected older own-chat records
  without editing stored text on read; retain foreign-provenance rejection.
- Extend isolated browser acceptance through normal-plan switching, partial results,
  panel reopening and new-chat isolation. No new model calls or live data changes.

# Bounded analytical conversation — 2026-10-25

- Add scoped input discovery, bounded oversized-header probes and operation-specific
  feasibility assessment through shared services, typed MCP tools and CLI entry points.
- Add a role-neutral model/tool loop with stage-specific schemas, budgets, verified
  analytical reads, explicit statistic coverage and preserved partial evidence.
- Persist session evidence in the owning conversation and show it compactly in chat;
  restoring it never repeats model calls or data reads. Preserve workflow authority.
- Record sample uncertainty, real-input strategy acceptance and small-model failures.
  Sampling writes/statistical fits remain absent; role reassignment, structured agent
  communication and simulated Linux-server tests follow a successful data journey.

# Confirmed submission status — 2026-10-24

- Distinguish failed-before-dispatch, recorded-run and unconfirmed submission states
  in Planner error messages using read-only receipt reconciliation.
- Record the unresolved invalid-columns report and request its exact prompt for
  routing reproduction; do not claim an unverified model/context cause.

# Analytical routing and timeout recovery — 2026-10-24

- Route complete CSV profile requests without a model through both conversation and
  submission entry points; retain explicit method-selection semantics and backend gates.
- Advertise an analytical-routing revision and block profile dispatch to older APIs.
- Reconcile failed submission receipts on refresh and identify restored saved proposals
  without resending or executing. Add routing and browser recovery regressions.

# Column quality and grouped exploration — 2026-10-24

- Extend shared full-file profiles with exact once-only/repeated-value metrics, raw and
  declared missing counts, duplicate-row/key checks and per-group distinct counts.
- Add bounded state limits with explicit analytical errors, typed MCP options and
  shared CLI/Planner contracts; no arbitrary code or dependency installation.
- Add CSV Columns/Explore pages with direct filtering/grouping, selected chart measures,
  source verification and stale-response protection. Stop waiting cancels the browser
  request; backend reads remain bounded, and new views are not durably saved.
- Independently verify real-data quality/group counts in temporary copies; statistical
  inference, model fitting and broader task completion remain future work.

# Full exploratory-analysis task — design only (2026-10-24)

- Record quality, descriptive, relationship and adjusted-analysis stages, shared
  service/MCP/agent boundaries, frontend acceptance observations and implementation order.
- Preserve analytical baseline and earlier scope; no runtime or statistical validation
  delivered by this documentation update. Memory and model training remain parked.

# Analytical delivery — 2026-10-24

- Add persistent Ollama model discovery/selection for API requests, pinned per request.
- Add complete-source CSV profiles, sectioned codebook labels/coverage, typed source
  references, verified filtered pages and explicit streaming grouped CSV exports.
- Share analytical services across workflow, MCP and CLI; preserve deterministic gates.
- Add Results profiles/group charts and optional bounded post-run model assistance.
- Verify real diabetes inputs using independent counters and normal execution in a
  temporary project; document exact frontend retest and limits. Memory remains parked.

# Workflow-first agent delivery order — documentation only (2026-10-23)

- Preserve complete analytical workflow before independently callable/selectively orchestrated roles. Record model selection as the next proposed slice; permissions remain stable, memory redesign parked. No runtime changes.

# Analytical execution and agent-role assessment — documentation only (2026-10-23)

- Preserve the five-stage model/table/full-data/execution-assistance/frontend plan and compare selective roles, one coordinating loop and dynamic specialists. Correct product assumptions using official sources; no runtime implementation or comparative benchmark delivered.

# Analytical inspection/codebook proposal — documentation only (2026-10-23)

- Record step-4 feedback, full-file analytical profiling and mapping requirements, frontend audit-before-edit promise and proposed bounded execution assistance. Explain actual MCP/shared-service wiring and planned parity. No runtime functionality or tests delivered.

# Memory options parked; data-test preparation next (2026-10-23)

- Clarify mutable content/priority with recoverable older versions, preserve combined/separate curator roles and separate/common memory layouts as undecided alternatives, and record controlled scale-test preparation as the next priority. Documentation only; no tests or runtime changes.

# Memory A direction — documentation only (2026-10-23)

- Record the operator's non-forgetting shared JSON and separate knowledge-management agent requirements for A. Preserve historical designs, compare diagrams and flag superseded assumptions. B unchanged; no runtime implementation.

# Memory architecture clarification — design only (2026-10-23)

- Record role-specific memory, agent-led semantic curation, deterministic scope/version management, domain indexing and minimal export/restore direction. No runtime, cross-chat sharing or model-training behavior added.

# Checkpoint 29 — private knowledge delivery plan (2026-10-22)

- Document dependency-ordered storage, bounded Critic capture, same-chat retrieval/corrections, compact UI/CLI integration and measurable acceptance. Reuse existing agent and SQLite boundaries; cross-chat memory and model training remain deferred. Documentation only; no runtime behavior changed.

# Checkpoint 28 — exact inspections and closeout acceptance (2026-10-22)

- Add zero-model typed proposals for exact supported Inspect submissions; normal UI sends use durable receipts with Inspect on send ON or OFF. OFF prepares only; ON permits bounded read batches of 1–4 sources / 1 GiB aggregate. Preserve no replay, per-step source/contract/chat binding, cancellation and partial results. Default TSV discovery to tab.
- Share CLI/MCP discovery through one bounded service; add CLI submit-inspection and MCP discover_dataset with fixed read-only scope. Preserve legacy inspector contracts and reject broader custom input roots in the new MCP tool. Fix relative CLI project-root resolution.
- Exclude competing recorded-view schemas for explicit new workflow requests. Retain the unsuccessful paired trial and separate corrected vector retest; recommendations remain optional/OFF without a demonstrated benefit.
- Keep graph dragging styling across React selection renders, while preserving frame-based motion and exact plan identity. Record complete acceptance, limitations and checkpoint-29 direction without Git/publication or live-service changes.

# Checkpoint 28 — raster technical metadata and opacity feedback (2026-10-22)

- Add bounded typed TIFF technical metadata and expandable Overview details: driver/storage, CRS WKT, extent/transform, per-band blocks/color/units/scale/offset, stored metadata tags and exact band-1 overview header sizes. No pixel statistics/histograms are computed; retained tags are explicitly not recomputed evidence.
- Keep old results readable and metadata budgets explicit. Compare synthetic results against the installed gdalinfo CLI, with no new runtime dependency.
- Add opacity endpoint labels, percentage feedback and a responsive native slider; exercise both endpoint drags, keyboard controls and zero source rereads. The original reported fault is not yet reproduced; do not claim its root cause resolved.

# Checkpoint 28 — characteristics-first spatial discovery (2026-10-22)

- Add metadata-only TIFF, closed GeoPackage and Shapefile discovery through the existing bounded worker, durable interface runs and `discover-dataset` CLI. Bind no-follow opened components, stream package hashes, and reject changed sources, unsupported companions and active/WAL-mode GeoPackages.
- Show provisional versus completed evidence and scoped driver counts/CRS/fields or dimensions/bands/NoData; keep detailed characteristics in Overview and existing bounded maps/pixels separate. Preserve conversational layer selection without requiring an old geometry preview.
- Keep GeoJSON and legacy spatial CLI/MCP inspectors on their existing bounds. Record restart/no-replay behavior, measured limits and remaining checkpoint work in the discovery guide and `context/WORK_RESUME.md`. No added agent, container or dependency.

# Checkpoint 28 — characteristics-first CSV discovery (2026-10-22)

- Record the baseline, revised structural/user target, agent and Docker responsibilities, staged delivery and remaining knowledge/learning gates.
- Share no-follow source access and one streaming CSV inspector across existing service/CLI/MCP and interface inspection paths. Probe columns before planning; supply scoped characteristics without sample values.
- Publish preliminary characteristics during a durable read, then exact parsed counts and SHA-256. Preserve cancellation, change detection, no-replay receipts and bounded previews; distinguish stat consistency from immutable snapshots.
- Add large-CSV progress/preview UI, preserve separate transformation/exploration limits, and version inspection submission as `streaming-csv-v3`. Spatial discovery and zero-model inspection routing remain future stages.

# Checkpoint 28 — saved inspection history visibility (2026-10-22)

- Put saved workflow runs at the top of Execution History with input filenames, operation labels, timestamps and direct outcome access. Preserve the current workflow and existing cancellation/recovery controls; opening history performs no execution.

# Checkpoint 28 — same-chat sources and conversational results

- Version the source-binding Planner contract as `inspection-source-v2`; stale APIs block before submission. Identify mismatched operation/input formats, and extend actual-model acceptance through the final CSV transition.

- Reject stale historical input paths before saving explicit inspection proposals; bind the latest requested source in the decoder and retain one bounded correction.
- Add typed conversational vector layer/raster band-render settings with current-run validation and explicit bounded display reads.
- Add backend-formatted recorded-fact explanations (model-free for exact factual questions) and display acknowledgments; preserve workflow/history and avoid inferred statistics, domain claims or authority.

# Checkpoint 28.3 — vector-first spatial views

- Add scoped source-verified vector layer samples, display reprojection, visibility/fit/selection and linked attributes through the existing Results tabs.
- Add bounded raster grayscale/ramp/RGB/class rendering, NoData transparency, sampled ranges and exact source-pixel inspection through shared UI/CLI services.
- Preserve saved evidence, source-change rejection and write authority; add worker/concurrency limits and synthetic resource measurements. Fix Planner/graph/Outcome grid overlap and account for visible docks when resizing. No new agent, dependency or live-service changes.

# Checkpoint 28.2 — bounded local spatial inspection on send

- Extend the remembered Inspect on send setting to single GeoJSON, GeoPackage, closed Shapefile and self-contained GeoTIFF metadata tasks using shared submission/run services.
- Bind supported sidecars and adapter contracts; inspect private snapshots with worker resource limits. Keep mixed/write workflows, multi-step and unsupported inputs on the ordinary review/Execute path.
- Preserve read-only result schemas, geometry snapshots, cancellation and durable no-replay receipts. No live services, dependency installation or model training.

# Checkpoint 28.3 — typed recorded-result exploration

- Rename the preference to Inspect on send, retain the current bounded CSV disclosure, and remove redundant saved-plan text from the chat composer footer.

- Add hash-verified complete bounded CSV filters, stable sorting/paging, source column profiles and original row identities through shared interface/CLI services.
- Connect filtered complete chart summaries and one-shot Planner result_view proposals without workflow replacement or execution. Add displayed map extent/type details.
- Keep existing previews, write controls and ten manual chart types; broader spatial/raster, scale, grounded explanations and learning gates remain open.

# Checkpoint 28.1 — optional bounded capability acquisition

- Add explicit default-OFF bounded CSV inspection on send through existing execution services, exact source/revision/contract binding, durable no-replay receipts, browser recovery and shared CLI submission.
- Document non-RL learning alternatives; no new learned policy or model training is delivered.
- Record requested format-independent inspection-on-send expansion and unchanged 28.3 visualization order; documentation only.
- Record deferred Codex/data-specialization comparison and DeepSeek Harness research; no benchmark, integration or runtime change.

- Reject unrelated PostGIS/report/transform steps in narrowly recognized single-file metadata-only conversation requests; focus inspector decoding and preserve the bounded correction budget.

- Add a per-chat default-OFF acquisition switch and Planner-owned typed CSV text candidates; existing supported operations do not trigger candidate tests.
- Test closed definitions in a resource-bounded, scrubbed Linux worker using synthetic, held-out, negative and effect checks. No generated Python, network primitive or dependency installation is exposed.
- Add bounded read-only Critic assessment, private hashed attempt receipts, explicit exact-digest promotion, and install-and-update planning without execution authority.
- Register fixed text adapters through the existing package/catalog/graph/CLI/execution services; preserve legacy projection manifest hashes and independently verify produced values and source lineage.
- Add shared CLI controls, function-based examples, browser/actual-model evaluation drivers and explicit later learning/visualization/private-memory gates. One actual-model OFF/ON/changed-input-reuse profile passed (five calls; Critic suitable); earlier failures and narrow contract-routing fixes are recorded without a general reliability or speedup claim.

Chart interaction: add consistent click/keyboard details across all ten chart types, including verified aggregate slices and histogram/box/summary statistics. Outside click, blank-chart click or Escape dismisses details; changing data/axes clears them. Existing table-row linking stays independent.

Runtime/UI follow-up: report the actual Planner contract in API health/startup and check it before a conversational model request. An incompatible runtime is blocked before model invocation. Remove the extra Information button; select a block to reopen the Inspector and X to close it.

Planner/UI follow-up: focus CSV calculation contracts for broad explicit skill selections; mark runtime diagnostics csv-revision-v3 and identify missing markers as legacy API. Add an Information-panel X, width recovery and reopening from its button or node selection.

Planner revision follow-up: recognize “Add a calculation creating doubled = amount * 2” and “Do not use PostgreSQL or PostGIS”; use the validated existing CSV inspection to scope filename-free calculation follow-ups. Preserve bounded correction, typed argument checks and separate authorization.

Planner follow-up: CSV requests that explicitly exclude PostgreSQL/PostGIS no longer expand descriptive spatial schemas solely because of those negative mentions. Unexpected-field correction now instructs removal of undeclared properties without exposing unknown field names. Explicit skill selections and backend validation remain unchanged.

# Checkpoint 27.3 / 27.4d — analysis and stable graph layout (2026-10-20)

- Preserve chat graph positions across restoration; reserve free space for new operations, outcomes and Critic nodes in both orientations. Add return-lane connections and distinct recorded/advisory evidence styling.
- Put the warning Allow writes switch beside Authorize/Execute, sharing Settings' backend session policy and stale-authority invalidation.
- Add horizontal bar, column, line, area, pie, donut, scatter, histogram, box and summary views, scoped presentation settings and explicit verified full-CSV count/sum/mean/min/max grouping through shared API/CLI services.
- Capture bounded WGS84 lines, multipart geometry, polygon holes and literal attributes alongside compatible point snapshots; link map/table/attribute selection without current-file or tile reads.
- Fix selected prerequisite closure, explicit source-path grounding, omitted-inspection/arithmetic coverage and occupied-CSV proposal correction; narrow spatial sequences use typed argument decoding.
- Index existing Critic method suggestions separately from immutable successful-method metadata, with provenance, own-chat visibility and fail-soft status. Request structured assessments with a 15-second request bound.
- Verified 1,825 backend tests and final-profile six correct actual-model workflows with changed reuse fixtures. Optional Critic timed out in all six; earlier failures and limitations are preserved in the technical acceptance report.
- Add an isolated actual-model evaluation driver and extend chart/map/layout/write-policy regression journeys. Broader BI/GIS rendering is planned as 28.3; capability/learning/private-memory pre-demo gates remain unchanged.

# Checkpoint 27.4c — Results workspace and verified CSV inspection

- Refine result views into connected page tabs with a shared content surface, clear page headings and keyboard tab navigation; preserve operation selection and view state.
- Replace nested Outcome cards with operation-selected Overview/Table/Map/Chart/Checks views; add View output, a visible divider, expansion and full-width narrow-screen access while preserving the graph.
- Add loaded-row search/sort, column visibility, 25-row paging and linked table/chart/point selection. Maps gain pan, zoom, Fit extent and selected-point coordinates; unsupported views explain their limits.
- Add explicit hash-verified bounded CSV artifact reads using the same API/CLI service. Preserve recorded delimiters, reject changed/missing/unsafe artifacts and mismatched scope, and ignore delayed responses after context changes. Reads do not hold the execution-progress lock.
- Keep saved snapshots as default. No implicit model/operation/database/tile request or permission change occurs during visualization; larger reads require the explicit Load verified CSV action. Full-file analytics, broader geometry, export and remaining checkpoint gates stay open.
- Verified 1,804 backend tests, frontend typecheck/build and 63 synthetic browser cases, including 10 Results cases and existing CSV/adapter/Planner/retention/calculation/visualization journeys. No live-service acceptance or publication is claimed.

# Checkpoint 27.4b — recorded charts and point maps

- Add collapsible per-row bar/scatter charts from saved table previews, bounded to 20 rows/32 columns with explicit omissions, sample scope and numeric display limits.
- Capture first-layer WGS84 Point snapshots during shared vector inspection, capped at 32 examined features. Show offline longitude/latitude maps, CRS, skipped/truncated counts and a geometry snapshot digest; unsupported and legacy data remain explicit.
- Bind visualizations to existing recorded operation/chat/plan/run scope. Opening views makes no model, workflow, file, database or tile request; drafts inherit no results. CLI receives the same vector snapshot contract.
- Keep polygons/lines, multipoints, projected/reprojected or multilayer maps, arbitrary raster/database views and full-file chart aggregation outside this slice. Existing pre-demo capability/learning/memory gates are unchanged.
- Verified frontend typecheck/build, 1,792 backend tests, eight visualization and 12 recorded-calculation browser cases using temporary fixtures. Narrow-panel screenshots were inspected; model responses are fixtures, not live-model acceptance.

# Optional capability acquisition — design clarification only

- Record checkpoint 28.1 as OFF by default, explicitly enabled per task and triggered by a demonstrated capability gap after existing operation/recipe lookup, not workflow size alone.
- Define bounded candidate/test responsibilities, persistent reuse of accepted versions, separate installation/write/execution authority and measurable effort/correctness evaluation. No acquisition feature is implemented by this update.
- Preserve pre-demo acquisition/learning/private-memory gates and checkpoint history; record pending graph placement/connections and prominent warning-icon write controls as checkpoint 27 work.

# Fix evidence-only recipe authorization

- Preserve conservative plan gates when compilation otherwise produces an evidence-only recipe with no trusted approval-required operation. This fixes `recipe has no approval-required steps` during Authorize.
- Add optional recipe-step `additional_approval_required`: it can strengthen registry requirements, never lower them. Omit false defaults from canonical serialization; ordinary writer recipes retain existing identities. Corrected evidence-only recipes get new scope/digests and require fresh authority; historical records are preserved.
- Recheck every approved step's authority before dispatch. Keep Authorize free of execution and retain session/revision/expiry checks.
- Verified 1,787 backend tests, frontend typecheck/build and browser reproduction of the failing authorization shape, using temporary fixtures and mocked PostGIS validation. No live database/service operations.

# Fix development hook-order failure during authorization

- Reproduce the exact App hook-order mismatch when a plain TypeScript hook gains an effect during Vite hot reload.
- Reload safely for source `use-*.ts` changes; restore saved chat/workflow state without automatic authorization or execution. Unsaved UI edits may reset during development updates.
- Add an isolated Vite/browser regression covering initial authorization and post-update restoration/authorization, with no execution or React console errors.
- Verified: 1,784 backend tests, frontend typecheck/build, both development hook-refresh cases and seven Critic browser cases passed.

# Advisory Critic graph visibility — checkpoint 27 slice

- Show requested recorded assessments as a secondary dashed Critic branch, separate from execution status, validation and executable operations.
- Add compact findings/limitations and exact-run provenance; restore pending reviews with scoped read-only polling and link matching history records to the graph.
- Preserve successful outputs when Critic is unavailable; draft edits and unrelated chats cannot inherit a recorded assessment.
- Isolate backend test policy storage from a running operator session; bind plan approval authority to the project owning approval storage.
- Broader authorization interaction, enrichment/evaluation, generated capabilities, learning/RL and advanced memory remain unfinished.
- Verified 1,784 backend tests, frontend typecheck/build, seven Critic, 12 calculation/results and five runtime-write browser cases with temporary fixtures. Live-model quality/latency remains unverified.

# Runtime write controls — checkpoint 27.7 implemented slice

- Settings now changes write availability in the running API, with confirmed status, stale-update rejection, optional read-only lock and CLI control. No routine restart is needed; model configuration still requires one.
- Bind new managed approvals to session/revision through separate durable receipts. Recheck write dispatch, reject cached/direct bypasses and stale authority, preserve active-operation verification/partial evidence and readable old records. No overwrite operation is added.
- Main workflow/recipe and approved MCP paths integrate the policy. Specialized legacy GeoServer/promotion/rollback writes remain fail-closed in managed sessions pending their own binding support; standalone legacy explicit startup mode remains separate.
- Operator revised the demo gate: generated capabilities (28.1), learning/RL (28.2) and advanced private memory (29) must be implemented and validated before demo or real-data testing. These are unfinished; current evaluation uses synthetic fixtures. No Git/publication/live-service action.
- Verified 1,783 backend tests, frontend typecheck/build and 23 temporary-fixture browser cases; no live-model/database/service acceptance is implied.
- See docs/development/checkpoints/CHECKPOINT27_RUNTIME_WRITES.md for implementation boundaries and manual acceptance.

# Record runtime write controls and checkpoint 27 demo gate

- Document planned 27.7 runtime availability, shared session/revision enforcement, Settings status/switch, authorization invalidation, operation boundaries, CLI/migration requirements and measurable temporary-fixture acceptance.
- Preserve checkpoint numbering; deliver 27.7 before remaining evidence, visualization, evaluation and demo preparation. Separate overwrite from enabling writes. Keep RL/code acquisition/advanced memory outside demo prerequisites and packaging implementation after data/demo acceptance.
- Documentation only: no permission switch, authorization change, new operation, runtime agent or live-data action is implemented here. See docs/RUNTIME_WRITE_CONTROL_DESIGN.md.

# Recorded operation results — checkpoint 27.4a

- Show selected-operation formula, input/output paths, bounded table rows and readable independent checks; use shared cards in Outcome and durable history. Keep raw/audit details collapsed.
- Restore evidence by both chat ID and exact plan digest; explicit history selection binds the run, pending edits remove old evidence, and stale reads cannot replace a newer scope/selection. Guard delayed startup graph loads against replacing a restored chat; bind Critic commentary to the selected run.
- Report write-tools availability with the existing launcher flag. New CSV transforms retain up to 10 preview rows within the unchanged byte/cell limits; historical previews are preserved. No model call or execution is needed to inspect results.
- Verified 1,769 backend tests, frontend typecheck/build, 12 calculation browser cases and six recipe/cancel/recovery/restart cases with temporary files and fixture models, plus nine intercepted-API UI cases. Maps/charts, agent evidence evaluation, capability acquisition and optional learning remain future work. See docs/development/checkpoints/CHECKPOINT27_RECORDED_RESULTS.md.

# Record post-calculation delivery gates

- Document remaining checkpoint 27 result usability and agent/evidence evaluation, followed by proposed bounded capability acquisition, optional learning-policy experiments and private domain knowledge/corrections. Preserve checkpoint history and the 30+ cross-chat decision gate.
- Distinguish implemented services from future capabilities; no new agent runtime, generated-code executor, RL policy, model training or sharing is enabled by this documentation.

# Ground Planner reuse claims in available provenance

- Constrain generated reused_recipe_ids to supplied successful examples or successfully inspected sources; omit the optional field when no source is eligible. Refresh prompt/decoder constraints after each discovery exchange and before correction.
- Keep backend provenance/relevance checks and one correction; repeated unsupported claims report planner_reuse_unverified with useful model guidance and preserve plan/transcript. Ordinary planning requires no manual recipe selection.
- Preserve focused calculation hints across correction and report actual per-call prompt/schema sizes. Add discovery, history-preservation, relevance, HTTP and browser failure regressions; no extra model call or execution authority.
- Verified 1,769 backend tests, frontend validation and 13 isolated browser cases. One actual qwen3:4b-instruct planning check passed in one call (52.08 seconds) with no authorization/execution.

# Calculation request coverage after historical-record inspection

- Confirmed that a saved plan claimed doubled-column creation but actually contained only inspect_csv; the frontend did not lose a stored formula. Historical records remain unchanged.
- Check explicit calculated-column request coverage before accepting new conversational proposals. A missing operation uses the existing single correction attempt; repeated omission reports planner_scope_incomplete and preserves the saved workflow/transcript without execution.
- Clarified that Planner may propose approval-required operations without receiving execution permission; shortened simple calculation instructions without changing manifest permissions or the operation allowlist.
- Calculation-focused decoding binds inspection/calculation/export arguments to skill IDs, namespaces expression definitions and uses closed alternatives for exclusive CSV sources; full backend checks and the complete allowlist remain.
- Simple single-column requests can constrain the requested operation skeleton; the model still supplies all semantic arguments. General workflows retain flexible steps. One actual qwen3:4b-instruct check restored the temporary historical failure and produced the correct two-step plan/formula in one call (34.44 seconds), without authorization or execution.
- Added an isolated historical-restoration browser regression followed by actual corrected calculation, exact authorization, output verification and refresh. Verified 1,764 backend tests, frontend validation and six isolated calculation browser cases. This is a narrow coverage guard, not general semantic correctness.

# Inspector operation and audit clarity

- List actual current-plan operations with formulas and selectable graph links; flag an explicit calculation request whose saved plan lacks the calculation operation.
- Show readable formulas in calculation nodes and authorization review. Collapse raw arguments, group authority/observed facts and keep one performer line; move compact task history below operation content.
- Presentation only: missing operations are never fabricated and approval/execution rules remain unchanged.
- Verified 1,744 backend tests, frontend typecheck/build and 11 isolated calculation/CSV browser cases with real temporary-file execution and fixture model replies.

# Planner decoder schema and response diagnostics

- Conversational Planner now sends its structural Reply schema to the model endpoint. Decoder patterns/bounds are omitted for local grammar compatibility; full backend validation remains unchanged.
- Added explicit MODEL_RESPONSE_FORMAT compatibility mode, no silent fallback/retry, safe response-shape/finish/size diagnostics and separate output-token truncation handling.
- Required conversational proposal gates now bind upward from trusted registry contracts without recording authorization; repeated calculation schema unions are shared to reduce prompt overhead.
- Corrected misleading root JSON findings labelled as a plan-field type error. Truncated discovery replies cannot dispatch tools; existing workflows remain preserved.
- Verified 1,744 backend tests, frontend validation and 17 browser fixture cases. One real qwen3:4b-instruct planning check passed in one call with the exact request; no authorization/execution. See docs/PLANNER_STRUCTURED_OUTPUT.md for evidence and limits.

# Calculation planning repair follow-up

- Fixed schema focusing for “multiplied,” “divided” and new numeric columns; simple calculation requests receive relevant contracts without changing the full operation allowlist.
- Added a complete non-executing calculation reply example and grounded single correction, without automatic fallback plans or extra retries.
- Repeated schema-repair promises now report planner_repair_deferred, preserved schema findings and safe effort diagnostics instead of asking users for technical approval rules. Existing plans and authority boundaries remain intact.
- Verified 1,726 backend tests, frontend validation and 11 targeted browser fixture cases. Exact-wording, repair/preservation and HTTP regressions cover a deferral before successful planning. Live-model reliability remains unverified.

# Bounded calculations and cumulative Planner effort

- Added calculate_csv_columns through the shared table registry/runner, Planner, graph formula editor and CLI: numeric arithmetic/comparisons/conditionals, explicit missing behavior, fresh-output approval and independent row checks.
- Enforced definition size/complexity and shared four-model/two-discovery attempt budgets; optional launcher deadline and actual token-usage receipts. Explicit conversational recipe/assessment calls share the budget; the opt-in post-turn helper remains separately accounted.
- Verified 1,711 backend tests, frontend typecheck/build and 23 browser fixture cases; added a typed calculation example. No arbitrary Python generation, new agent/MCP server, RL or live-data changes. See docs/BOUNDED_CALCULATIONS.md.

# Planner-owned recipe discovery and reference browser

- Added bounded read-only search/inspect capabilities to the existing Planner through typed JSON exchanges and shared API/CLI services. Two discovery exchanges plus final generation/one correction cap Planner inference at four calls per turn; direct planning requires no extra discovery calls.
- Sanitized catalog structures omit registered private literals/descriptions/fixtures. Only parameterized/schema-enum definitions can compose automatically; other structures need current bindings in a normal validated plan. Own-chat evidence/history scope and final contract checks remain enforced.
- Recipe browsing is optional reference. Secondary discussion shortcuts sit under More actions; manual composition stays in Advanced and is labelled Validate composition and open draft. Replies/receipts identify reported reuse without granting authority or claiming new-data success.
- Added discovery/fallback/privacy/budget/timeout/contract-change and API/CLI tests, plus ordinary-chat browser discovery and fresh-authority execution. Verified 1,663 backend tests, frontend typecheck/build and 35 browser fixture cases. Local-model quality and remaining checkpoint 27 features are still unverified/pending. See docs/development/checkpoints/CHECKPOINT27_DISCOVERY.md.

# Checkpoint 27.2 — focused recipe browsing and Planner reuse

- Reusable recipes now switches between Recipe list and Keywords, showing one body at a time. Keywords open a filtered summary list; source evidence and Advanced authoring remain in details rather than the browsing list.
- Planner retrieves up to three current, evidence-matching own-chat methods (8 KB cap) and proposes ordinary validated adaptations. History OFF disables automatic retrieval; explicit own-chat selection remains possible. Old output/credential/authority bindings are excluded from examples, and changes during generation invalidate them. Interface and existing CLI share the same service.
- Reduced unnecessary prompt overhead with focused domain schemas, preserved allowlists/constraints, removed redundant rules/schema display titles and kept safe CSV output allocation explicit. Added safe stage/bytes/timing/schema-count diagnostics on model failures and successful receipts. Timeout configuration is unchanged; local-model latency still needs evaluation.
- Verified 1,653 backend tests, frontend typecheck/build and 35 browser fixture groups covering exclusive views, keyword filters, own-chat adaptation, different CSV inputs, fresh authority, timeout preservation and existing CSV/private-chat/recovery behavior. Remaining checkpoint 27 features stay documented as pending; no Git/publication or live-service change performed.

# Checkpoint 27.1 — automatic successful-workflow retention

- New durable executions capture operation contracts before dispatch and automatically retain eligible successful method metadata, tags and source evidence. No model call, authoring request or registration is required.
- Added transactional bounded indexing, semantic grouping with distinct run evidence, current-contract diagnostics, own-chat discovery and fail-soft indexing-only retry. No credentials, raw bindings, transcripts or reusable authority are copied into the index. Optional Critic failure cannot block saving.
- Reusable recipes shows automatic successful records alongside existing generalized templates, with operation order and recorded-outcome inspection. Existing Advanced controls remain. Shared API/CLI services preserve parity; runtime index is excluded from Docker build contexts.
- Verified 1,646 backend tests, frontend typecheck/build and 17 browser fixture groups (5 retention plus 12 existing Planner/recovery groups). Planner retrieval/adaptation and later checkpoint 27 work remain planned; old runs without snapshots, synchronous legacy execution and Snakemake export are not auto-indexed. See docs/development/checkpoints/CHECKPOINT27_RETENTION.md.

# Checkpoint 27 planning record — documentation only

- Recorded dependency-ordered automatic successful-workflow retention, Planner adaptation, optional Critic enrichment, artifact visualization, actual laptop evaluation and prototype/demo preparation, with measurable acceptance.
- Assigned human/Planner/Critic/backend responsibilities; preserved minimal routine human interaction, exact authority, optional Advanced generalization and deferred cross-chat memory.
- Linked the plan from README, current status and roadmap. No runtime, UI, dependency, Git or publication behavior changed.

# Agent-container CLI startup repair

- Fixed eager interface-package imports that made lightweight agent CLI startup require optional GIS libraries. Existing public API exports load lazily when requested; GIS execution still requires its declared runtime dependencies.
- Added fresh-interpreter regressions that block GIS imports and exercise the five existing agent-image contracts: CLI help, Planner/Executor/Critic manifests and recipe catalog. Full backend suite: 1,625 passed. Docker image revalidation awaits CI because no local daemon is running.

# Right-side outline action material

- Right-side header and authorization actions explicitly retain the shared outline edge gradient. Disabled header actions dim their text/icon and border rather than fading away the whole gradient; their disabled behavior is unchanged.
- Browser acceptance checks every header action plus the enabled Execute control after authorization. Solid-fill styling is unchanged.

# Workflow camera and recipe material follow-up

- Replaced fixed wheel jumps and competing CSS transitions with proportional frame-based zoom anchored at the pointer (within scroll bounds); buttons use the same camera animation, with reduced-motion support.
- Camera previews avoid rendering the full interface per frame; node dragging uses the displayed scale, retains fractional positions and reduces costly visual effects during interaction. Starting a pan or node drag stops zoom motion.
- Reusable recipe headings/disclosures use the outline edge-gradient material. Advanced controls remain available.
- Verified 1,620 backend tests, frontend typecheck/build and all six expanded Planner browser groups. Camera checks exercise wheel/trackpad-sized deltas, anchoring, drag persistence, recipe styling and unchanged plan identity; no camera interaction authorizes or executes a workflow.

# CSV Planner source-contract follow-up

- Exposed mutually exclusive file/ancestor sources in tabular argument JSON schemas, including both join inputs. Backend rejection of ambiguous sources remains unchanged.
- Conflicting-source correction now names the consumer step, explains metadata versus CSV-producing ancestors and tells Planner to omit the unused field, without raw Pydantic input dumps.
- Added regressions for correction through the actual conversation service and source-choice schemas. Verified 1,620 backend tests and frontend typecheck/build; model quality still requires laptop acceptance.

# Checkpoint 26 — Planner recipes and Critic outcome closeout

- Planner owns conversational composition and bounded recipe authoring; legacy Builder imports remain compatible. Normal users need no JSON or manual intermediate output paths. Explicit paths and semantic parameters remain reviewed inputs.
- Recipe candidates use isolated fixture tests and separate Critic review before optional registration. Current-chat candidates restore without regeneration.
- Requested outcome assessment runs in the backend after durable execution, caches bounded Critic findings and cannot override deterministic status. Failures preserve execution evidence; explicit assessment retry never repeats operations.
- Preserved cancellation, conservative recovery, private-chat ownership and exact write authorization. Added natural-language browser acceptance and backend regressions; see docs/development/checkpoints/CHECKPOINT26_CLOSEOUT.md for verified scope and deferred work.

# Checkpoint 26 — reusable recipe composition and durable runs

- Added versioned JSON recipe definitions with typed bindings, exact hashes, CSV output contracts, deterministic expansion and shared operation validation. Three builtins and explicit registration reuse the existing recipe executor; historical recipe formats remain compatible.
- Planner can select bounded discovered recipes. The interface supports recipe composition and chat binding. On-demand Builder proposals run synthetic fixture tests before a separate Critic review; one explicit registration retests the exact candidate and grants no execution authority.
- Main-workflow execution now has durable background runs, cooperative cancellation after active verification, per-step previews, restart interruption detection and safe recovery proposals. Read-only recovery excludes completed steps; write recovery uses fresh targets and fresh authorization, without automatic write reuse/retry.
- Added shared API/CLI adapters and isolated backend/browser acceptance. Fixed spatial inspection/evidence paths outside the shell working directory, rechecked authorization before later writes, and preserved existing synchronous endpoints. Snakemake export remains synchronous.
- Verified 1,600 tests, frontend typecheck/build and 22 production-browser fixture groups; local-model quality and live-service acceptance remain unverified.
- See docs/development/checkpoints/CHECKPOINT26_RECIPES_AND_RECOVERY.md for acceptance and unfinished checkpoint work. No live-service or Git/publication action performed.

# Chat history clarity and deferred cross-chat memory

- Planner schema-repair permission deferrals now receive one bounded correction instead of being saved as successful empty proposals. Repeated deferrals fail visibly and preserve the previous workflow; genuine missing-input questions remain supported.

- Added an OFF-by-default Automatic method notes helper: independent typed Planner boundary, one serial request after changed validated workflows/graph bindings, private exact-scope cache and unvalidated-note receipts. Failures preserve plans; OFF/source changes invalidate results. Settings opt-in and shared API/CLI inspection require no manual method-management steps. Evidence learning and cross-chat sharing remain deferred.

- Documentation only: recorded a proposed independent method-memory helper, stable Planner contract, agent/service responsibilities, laptop resource/evaluation gates and deferred integration. No runtime or UI behavior changed; automatic notes and cross-chat sharing remain deferred.

- Persist Chat memory across chats and refreshes using one browser preference, migrating the initially open chat’s old setting once. Settings’ Include private declarations switch also survives reopening and refresh. Chat contents remain isolated.

- Simplified chat memory to one per-chat ON/OFF switch. Chat selection restores its own latest validated workflow directly, recreating a missing proposal artifact without model regeneration. Removed method generation/review/selection controls from normal UI; experimental API/CLI is retained, and automatic notes remain deferred.

- Added an OFF-by-default method-memory agent prototype: explicit current-chat source selection, one-shot generation, editable proposals, versioned reviewed/unvalidated saves, deletion and deliberate Planner inclusion. Shared backend API/CLI checks enforce feature gates and private ownership. Local-model quality remains operator acceptance; cross-chat/background features remain deferred.

- Chat presentation: compact disclosure headings, role-labelled saved-history bubbles, grouped collapsible context controls and a draggable message-area separator. Removed the repeated title below the chat selector.

- Renames controls to Saved chat history and Include recent chat messages, explaining that OFF retains the workflow and transcript.
- Adds Context sent to Planner with distinct next-request settings and actual completed-request inclusion counts; opening-message/workflow fields remain compatible with older records.
- Defers cross-chat memory until checkpoint 30 or later, with proposed intervening operational and single-chat privacy scopes; no sharing feature, agent or dependency is added.

# Checkpoint 26.1 revision — one conversation, one task

- Removes separate task controls and cross-chat linking; each conversation automatically owns private transcript/plan memory.
- Retains context when changing between spatial and CSV work; new chats start independently.
- Saves private memory/conversation state atomically and preserves legacy JSON/former shared-task records without importing their live foreign context.
- Remembers validated graph edits within their owning conversation; identical generated workflows reuse immutable definitions while preserving private request histories and strict reviewed-plan storage.
- Cross-conversation sharing remains discussion only; semantic summaries, indexed core facts and curator corrections are not implemented.

# Checkpoint 26.1 — task-scoped planning conversations

- Adds explicit tasks within one chat and cross-chat continuation, with source-linked bounded history and task-specific dataset context.
- Commits task/conversation updates atomically in local SQLite; preserves legacy JSON and rejects stale revisions/unsafe storage.
- Adds Planner task controls, explicit validated workflow binding and CLI/API parity. Switching clears workspace authority; no extra model/dependency/background agent is added.
- Indexed core memory, curator corrections, templates and remaining checkpoint 26 orchestration are not implemented.

# Planned project memory — documentation only

- Records task separation across chats, source-linked versioned memory, curator proposals for corrections/freshness, optional historical retrieval and reusable methods.
- Defines frontend/backend/API/CLI changes and dependency-ordered checkpoint 26 slices with measurable acceptance.
- Defers implementation for laptop capacity; documents lightweight local indexing and on-demand curation. No runtime capability, dependency or agent is added.

# Checkpoint 25 — persisted library browsing and dataflow clarity

- Reopens verified saved scan inventories in expandable scan/library/function lists with bounded lazy pagination.
- Connects information-card inputs, operations and planned/recorded results with themed arrows and declared step dependencies.
- Indexes examples by function; preserves historical checkpoint paths.
- Documents existing conversation history, summary options and proposed output visualization/demo acceptance for checkpoints 26–27; no new agent-history implementation.

# Checkpoint 25 — shared contracts and automatic library discovery

- Matches library discovery controls to Settings styling and reuses the readable sliding ON/OFF switch; clarifies persistent installation versus candidate scanning.

- Catalogs existing operation contracts and installed adapters consistently across backend, CLI, Planner and Add.
- Statically discovers installed Python declarations/signatures/docs without importing candidate modules; records bounded, hash-verified snapshots and incomplete coverage.
- Adds a tested data-only CSV projection package with explicit installation, exact package binding, separate workflow approval and verified lineage.
- Adds Operations & libraries in Settings and a complete temporary-backend browser journey.
- Pins Playwright and isolates browser/audio test downloads from normal/shared browser caches.

# CI frontend dependency coverage

- Installs pinned pnpm/locked frontend dependencies and supported Node before the offline suite; frontend typecheck/build also runs in CI.
- Makes dependency checks consistent across graph regression tests; CI explicitly requires them rather than silently skipping.

# Read-only startup recovery and readable graph selection

- Loads saved workflow sources at startup and restores the remembered saved revision, falling back to the current conversation’s existing saved proposal.
- Protects open plans, pending edits and stale conversation replies; recovery makes no model call, new save, approval or execution.
- Increases graph selector labels/options to readable 13–14 px text.

# Resizable workflow workspace and collapsible results

- Adds bounded Planner/information panel drag handles with keyboard adjustment and optional saved widths.
- Shows a recorded, read-only outcome block for the matching current workflow; editing/switching scope hides it.
- Makes per-operation outcome details and workflow-source groups independently collapsible.
- Records operator-reported success of the seven-operation CSV workflow; no automatic rerun is performed.

# Saved plan restoration and input presentation

- Restores the exact current plan when opening a saved graph from either navigation path, clearing stale presentation/review state without granting authority.
- Groups equivalent bare/relative input references for display while preserving stored arguments and hashes.
- Distinguishes blue input resources from cyan tools and contains long node labels.

# Exact step-numbering diagnostics

- Exposes the trusted sequential-ID rule in schema findings and the bounded correction request, including dependency/data-reference repair.
- Documents that numbering corrections preserve producer identities and cannot bypass validation or grant execution authority.

# CSV inspection versus artifact dataflow

- Makes both planner prompts explicit that CSV inspection returns metadata, not a CSV-producing intermediate.
- Adds a first-transform path/later-transform source_step example and names invalid consumers/references in policy findings.
- Tests a model correction from an inspection source_step to the original input path without weakening validation.

# Conversation correction findings and readable switch

- Gives the one correction attempt the bounded rejected candidate and actual schema/policy findings.
- Reports those findings through the API and Planner instead of an empty generic generation failure.
- Changes history selection to a sliding dark bracket with bright selected text and visible connecting track.

# Sliding history-context switch

- Shows Off left and On right, with a light active thumb sliding along a connecting track.
- Retains keyboard/screen-reader switch behavior and respects reduced-motion preference.

# Timeout mitigation and declared input visibility

- Adds optional trusted MODEL_REASONING_EFFORT forwarding, preserving model defaults unless explicitly configured.
- Gives model timeouts specific guidance without automatic retry or execution.
- Shows declared input file nodes and exact source/intermediate/output references in planned graphs.
- Replaces the history checkbox with a same-line accessible On/Off switch.

# Bounded conversation history and model diagnostics

- Retains full transcripts while bounding recent model history and total prompt bytes; removes duplicate schemas.
- Adds an explicit previous-message context control and last-completed-turn usage display, preserving the current workflow.
- Reports safe model failure codes and guidance without inheriting historical execution authority.

# Planner model failure handling

- Fixes function-local imports shadowing model exceptions in the HTTP handler, which caused socket hangups on conversation model failures.
- Adds HTTP regressions for model HTTP 404 and missing model configuration; failures return bounded JSON without execution.

# Checkpoint 24 — bounded tabular workflows

- Adds eight typed pandas/table-bridge operations to planner, graph, shared execution and CLI.
- Preserves string identifiers, bounds previews/data, verifies output/source hashes and records intermediate lineage.
- Requires exact authorization for create-only CSV outputs; rejects unsafe paths, incompatible references and arbitrary expressions.
- Adds structured parameter editing and bounded outcome tables; records partial CSV outputs on failed attempts.
- Verifies 1,484 backend tests, frontend typecheck/build, six real-backend CSV browser checks and nine spatial/UI regression groups.
- Adds public fixtures, typed examples and manual acceptance; orders remaining registry, orchestration and prototype work as checkpoints 25–27.

# Paired review layout and browser regression

- Restores left-aligned headings/descriptions/labels with right-edge operation/value/status pairs.
- Fixes the shared legacy 58% value-width cap and preserves file/identifier casing.
- Places Authorize/Execute on one row without resubmitting approval or scrolling away after success.
- Makes Snakemake choices scroll from the top while search/close stay pinned.
- Removes camera interpolation/draft-ID instability and verifies interactions in isolated production Chromium.

# Drag previews and checkpoint review

- Removes whole-App updates from node-drag frames and keeps connected curves/labels tracking the preview.
- Aligns inspector values with Outcome/review and preserves identifier/boolean casing.
- Pins yellow/orange Snakemake choices above the scrolling Add list.
- Documents remaining frontend acceptance and final review gates before any requested commit/push.

# Main-workflow Snakemake export and verification

- Adds Export to Snakemake and Verify Snakemake package to Add and conversational Planner.
- Binds a saved original plan and verified successful source evidence; retained operations reuse results without reexecution.
- Requires exact plan authorization for package creation, statically verifies its source scope/hashes and records export history.
- Blocks missing/tampered source evidence, changed scope, invalid topology, expired authority, package tampering and symlinks.

# Pinned Add panel and smoother form typing

- Keeps Add search/close above a separately scrolling list and darkens the translucent whole panel.
- Isolates Add search and authorization field typing from workflow rendering.
- Emphasizes the 30-minute authorization duration and aligns full-width Outcome content to the right.

# Information-panel and block-toolbar alignment

- Aligns Outcome/review values and status to a common right edge, with consistent labels and typography.
- Moves detailed validation JSON into a disclosure and labels outcome artifact references.
- Aligns Add and other block action icons/text on one baseline.

# Host launcher configuration and secrets

- Loads allowlisted non-secret .env settings as data, preserving terminal overrides.
- Resolves host service defaults and secret-file paths so the local API can use the existing PostGIS configuration.
- Keeps passwords in files and startup output limited to readiness; .env cannot enable writes/overwrite or override operational roots.
- Preserves isolated acceptance endpoint and missing-secret overrides.

# Authorization review and execution diagnostics

- Aligns review typography, inputs, operation headings and parameter rows; brings status/failure messages into view.
- Keeps layout-only node dragging available during review/run and avoids interrupting active drags with review fitting.
- Adds secret-free PostGIS/evidence failure codes and failed-step recovery guidance for governed execution conflicts.

# Outline edge tint and timeline alignment

- Fades Outline color from the top/bottom edges into a clear center.
- Aligns compact timeline connectors and markers, improves label spacing/tooltips and refines selected/running frames.
- Adds a focused frontend inspection-to-PostGIS acceptance walkthrough.

# Optional conversation skill selection

- Restores persistent optional skill selection below Send, with automatic planning when empty.
- Records per-turn selected/workflow skills and displays additions/removals; restores selections from saved chats without inventing legacy metadata.
- Clarifies that GeoJSON-to-GeoPackage conversion needs an output path, not a database schema or mandatory layer names.
- Adds staged frontend acceptance and a 27-case results template.

# Conversational Planner and compact workspace

- Adds recoverable planning dialogue with clarification, validated complete revisions, bounded transcripts and stale-turn protection.
- Preserves the current plan while composing/waiting/failing and keeps authorization/execution separate.
- Adds compact expandable timeline/block controls, near-white Outline text and animation-frame bounded graph dragging.
- Documents frontend dialogue and staged PostGIS acceptance.

# Hue-matched material and familiar pin gestures

- Tints translucent fills with their semantic border color and simplifies Add's label.
- Adds bidirectional pin dragging, Alt-click break, Ctrl-drag atomic rewiring, pin/block context menus, hover feedback and pin-to-empty add/connect.
- Supports right-button canvas pan while retaining governed DAG validation and approval boundaries.

# Governed operation dependency editing

- Adds visible Add/Delete/Move/Connect/Disconnect/Parameters controls, inspector dependency editing and data-port connections for current plans.
- Adds optional digest-bound dependencies with cycle/reference/mandatory-ancestry validation; historical plans retain their existing digests and sequential mapping.
- Docks zoom/legend defaults lower-left, unifies scrollbars and gives Outline a half-transparent fill with opaque content.
- Keeps operation drafts blocked until validation/storage and rechecks authorization for changed scope.

# Refined timeline material and status readability

- Makes Outline the initial material while preserving prior text-color choice and later explicit preferences.
- Fixes filled Evidence-backed status foreground and applies material to Governed/Draft badges.
- Separates timeline statuses, track and stage labels; fills stage labels only and frames selected/running stages instead of all event cards.
- Adds timeline spacing; animation and further block actions remain subsequent work.

# Complete interface appearance coverage

- Adds selected outlines for Execution History and Outcome, with cyan Saved records/Settings/Advanced controls.
- Extends solid/outline and filled-text preferences to graph selection, timeline stages, workflow blocks and information surfaces.
- Preserves category/status colors, selected-node emphasis and separate authorization highlights.

# Configurable action-button appearance

- Adds Settings controls for solid-fill or transparent-outline action buttons and black/white filled text, with a live preview and browser-local persistence.
- Applies shared button appearance across header, planning and review actions, while retaining semantic Execute/Authorize colors and graph presentation.
- Adapts white-text fill shades for readable contrast; appearance changes preserve current workflow state.

# Separate authorization and docked execution controls

- Adds Settings gear, orange exclamation Authorize and yellow Play/Execute controls.
- Docks execution review, history and outcomes beside the graph, with responsive stacking.
- Removes the redundant read-only inspection checkbox; required operations use separate exact authorization followed by independently verified execution.
- Highlights authorization-required operations and retains approval digest/expiry checks.

# Repeatable interface acceptance

- Adds isolated source snapshots, public fixtures, deterministic proposal seeding, artifact audits and a 32-case operator test/bug/retest process.
- Keeps acceptance credentials and runtime records separate from normal workflows; preparation creates no approval or execution.
- Fixes the frontend API proxy to follow the selected launcher port.
- Keeps durable inspection runtime records out of Git.

# Planning context and inspector visibility

- Enlarges the context composer, removes redundant caption and keeps the inspector visible with Text planner.
- Starts Task history collapsed and adds governed input filename normalization.
- Documents proposed navigation; executable graph editing remains outstanding.

# Compact planning graph and suggestions

- Uses short generated workflow/intake titles with full step and request text in the inspector.
- Reuses Plan skill recommendations while typing natural-language planning context; additions remain explicit.
- Keeps top-navigation redesign and executable graph editing separate.

# Text planner skill selection

- Adds searchable, scrollable skill selection with readable names and removable tags.
- Aligns Text planner button styling and marks automatically saved graph proposals accurately.
- Keeps capability IDs, approval rules and executable editing boundaries unchanged.

# Direct text planning

- Adds Text planner agent: context composer, adjacent validated graph and automatic proposal storage.
- Introduces a generated-plan storage route that reports no human review, approval or execution.
- Retains validated plans after storage failures for storage-only retry.

# Conversation workspace simplification

- Shows only the active task stage and collapses history, recovery and technical controls.
- Combines reviewed Intent storage and plan generation into one explicit user action, retaining separate backend validation and recoverable planning failures.

# Planner runtime identification

- Exposes a loaded Planner contract revision through API health and launcher output.
- Clarifies read-only inspection approval guidance while preserving any extra model-proposed approval gate.

# Planner structure correction

- Adds an exact inspection response-shape example and one shared JSON/schema/policy correction budget.
- Revalidates fresh proposals and displays safe field findings; no authority or execution is inferred.

# Checkpoint 23 — metadata scope compatibility

- Recognizes a closed vocabulary of equivalent vector/raster metadata labels and complete enumerations; unsupported outputs still fail before Planner inference.
- Preserves immutable reviewed Intent, shows original and canonical metadata scope, and identifies unsupported labels in findings.
- Applies the same scope mapping during planning and storage and rejects changed derived mappings.

# Checkpoint 23 — actionable model diagnostics

- Distinguishes Intent/Planner model configuration, connection, timeout, rejection and response failures without exposing raw exceptions.
- Adds read-only API-process model settings inspection and frontend recovery guidance; launcher reports missing model selection.
- Makes conversation-and-execution layout an explicit completion criterion; broader capabilities remain later work.

# Checkpoint 23 — task/input workspace foundation

- Opens Task workspace directly to a fresh request; historical context remains optional.
- Adds existing-file and filename/relative-path input selection, visible pending draft graph and readable Intent response.
- Checks selected input availability before inference and rejects resolved input mismatches; CLI supports --selected-input.
- Restores Why ActionCharter and detailed current-status checkpoint history; only the current overview enters model context, with full-file digest retained.
- Governed execution continuation and complete live-demo acceptance remain in progress.

# Documentation organization

- Replaced the incremental README with capability-based onboarding and checkpoint-free workflow/agent diagrams.
- Added documentation/context indexes and audience/update rules.
- Shortened current status and preserved earlier README/status as labelled development snapshots.
- Clarified frontend-only startup versus the combined launcher; no execution contracts changed.

# Checkpoint 22O — closeout

- Consolidated current scope, acceptance limits and commit/PR instructions.
- Recorded explicit input selection and approval-free read-only continuation as Checkpoint 23 acceptance requirements.
- Documentation only; no execution authority or model behavior changed.

# Checkpoint 22N

- Added 12-case real-service integration matrix for reviewed Intent → plan → decision → recipe without execution.
- Saved-plan continuation displays readable reviewed objectives while retaining exact stored provenance.
- Scoped Checkpoint 23 around conversation/graph, governed continuation and a validated demo; broader capabilities deferred.

# Checkpoint 22M

- Extended reviewed-intent planning/storage to explicit inspect_raster metadata alongside vector metadata.
- Shared exact-scope checks, persisted selected capability and retained legacy vector compatibility.
- Added matching capability selector and raster lifecycle/rejection regressions; no execution authority added.

# Checkpoint 22L

- Added explicit history-free Intent reasoning, review, storage and recovery while retaining existing historical source checks.
- Added frontend Start without history and omitted unused graph history nodes.
- Added nullable-pair/citation validation and fresh-task lifecycle/API regressions; no inferred approval or execution.

# Checkpoint 22K

- Added one-current-stage navigation and automatic advancement after successful review/storage.
- Recovery opens the appropriate stage; edits invalidate downstream proposals; failures keep the stage and reveal feedback.
- Corrected labels for reviewed/stored artifacts; no new approval gates or backend authority.

# Checkpoint 22J

- Added bounded read-only review inventory and CLI parity.
- Added collapsible saved context/intent recovery with source rechecking, sorting and restoration of request/answers.
- Added regressions for stale sources, unsafe paths, damaged artifacts and limits; no inferred work authority.

# Checkpoint 22I

Explicit reviewed-intent plan storage, exact provenance/scope checks, existing Plan continuation and CLI parity; no inferred approval or execution.

# Checkpoint 22H UI correction

- Matched Context & intent to the established header button styling.
- Made retrieval prerequisites and checked-history selection visible; retained history loading/failure messages across query edits.

# Checkpoint 22H

- Added nonmodal context/intent panel with explicit history selection, review, clarification and bounded Planner handoff.
- Added typed frontend API boundaries, downstream invalidation and Intent/data/history plan graph projection.
- Added wide/narrow layout and exact frontend acceptance guide; no backend authority changes.

# Checkpoint 22G

- Added typed local Intent inspection/review/reopening and Planner handoff API routes.
- Added HTTP regressions for preserved approval, exact scope, stale context, unresolved intent and rejected authority fields.
- Updated current status and live API validation guide; no frontend controls or automatic execution.

# Checkpoint 22F conservative approval correction

- Accept and preserve an additional approval requirement on the exact reviewed read-only inspection plan. Report the gate explicitly; never infer or bypass approval.
- Added regression confirming true remains true and saving/execution/approval remain false.

# Checkpoint 22F diagnostic correction

- Exact handoff rejection now names field mismatches with bounded credential-redacted arguments. Scope checks remain unchanged.
- Added regression for detailed flag/path diagnostics and credential redaction.

# Checkpoint 22F

- Added rechecked reviewed-intent handoff to capability Planner for one exact read-only vector inspection.
- Added changed-path, extra-step, unsupported-skill and in-flight stale-source regressions.
- Updated current status and exact terminal acceptance guide; no plan saving, execution or frontend changes.

# Checkpoint 22E

- Added one bounded Intent re-evaluation for explicit answers and unresolved proposals; no forced status changes.
- Added canonical resolved-intent review, immutable storage/reopen CLI and runtime ignore rule.
- Added rejection regressions and terminal validation guide; Planner handoff remains separate.

# Checkpoint 22D

- Added explicit bounded clarification answers and reasoning-only Intent HTTP endpoint.
- Improved current-task/dataset clarification prompt; added redaction, bounds and HTTP stale-context regressions.
- Updated current status and terminal/API validation guide. No execution authority or frontend changes.

# Checkpoint 22C

- Added bounded reasoning-only Intent CLI with strict proposal validation and before/after context checks.
- Added fake-model regression tests and terminal acceptance guide. No frontend or execution authority changes.

# Changelog

## 2026-10-27 — typed table statistics and analytical reports

- Regression omission follow-up: statistics-v2 constrains the proposal's requested
  method/analysis/regression structure and cluster grouping requirements; providers
  ignoring the schema still fail deterministic policy. Clarification remains possible.
  Corrected generic omission advice and preserved table-statistics-v1 result history.
  Fixed covariance/variance request matching and unused descriptive selectors in
  regression-only proposals, exposed by a real-model synthetic acceptance run.

- Timeout follow-up: statistics-only requests use focused instructions/examples and
  relevant recipes instead of the general planning prompt. Preserves history, schemas,
  allowlist, deterministic policy and no automatic retry; model latency remains unproven.

- Extended existing CSV inspection with descriptive/grouped statistics, Pearson/Spearman
  matrices and numeric OLS coefficients, standard errors, P-values, confidence intervals,
  R-squared and diagnostics; explicit missingness/covariance choices and bounded scans.
- Registered typed MCP tools, Planner method coverage/catalog guidance and shared CLI
  access; optional scientific dependencies declared. No arbitrary code or new authority.
- Added recorded Outcome Statistics sections, Markdown download and terminal report
  reads. [Acceptance and remaining limits](docs/TABLE_STATISTICS_ACCEPTANCE.md).

## Checkpoint 22B — exact context review and storage

- Recheck selected source snapshots and confirmed context digest before immutable review storage.
- Reject stale/tampered context on reopening; keep review separate from plan approval.
- Add review CLI/API routes, runtime ignore rule, tests and validation guide.

## Checkpoint 22A — selected task-context retrieval

- Add bounded deterministic CLI/API retrieval with checked event citations, redaction and snapshot identity.
- Keep retrieval unreviewed and separate from approval, models and execution.
- Add selected-scope, bounds, tamper and snapshot tests; update current documentation.

## Checkpoint 21D — saved-task history recovery

- List independently checked task histories and reopen their source-backed context after restarting the interface.
- Keep historical inspection separate from active planning and execution authority; damaged histories appear as findings.

## Checkpoint 21 — task-history failure visibility and product sequence

- Stop planning with an actionable message if the task request cannot be recorded, so a failed plan cannot appear without a task ID.
- Prioritize reviewed intent and a task-centered agent interface before new data-tool families.

## Checkpoint 21C — current task and context inspector

- Capture explicit Planner request, selection, outcome/failure, plan-decision note, and matching governed run outcome under one current task ID.
- Show a checked, collapsible context view beside the graph and reopen the current task within the browser session.
- Preserve complete bounded request text in the original redacted event while previewing a short cited summary.

## Checkpoint 21B — local task-history API

- Add an explicit loopback endpoint to record a task request and subsequent history events, and a checked context endpoint.
- Keep historical decision notes separate from human approval authority and execution.

## Checkpoint 21A — task history foundation

- Add bounded append-only task events with redaction, chain verification and explicit CLI commands.
- Derive deterministic cited context from the first and latest task events without model or execution authority.

## Checkpoint 20 — verified authority and evidence graph

- Join exact saved Planner definitions to recipe definitions, and exact durable runs to stored traces, Critic records and releases in the read-only flow graph.
- Put routine graph digests behind expandable audit details.
- Add grouped read-only graph sources for saved plans, stored recipes, durable runs, and exported traces; show declared dependencies and recorded outcomes without changing execution state.
- Draw approval and result graph connections only when the existing independent inventory verification confirms the exact relationship.
- Link canonical Critic result records to fresh trace/report evidence by exact identity and content references in the read-only Assurance inventory.
- Link a verified Critic record and trace/report pair to an independently inspected immutable release manifest only when all component paths and digests match.
- Show bounded recorded output artifacts in durable-run graphs with producer links; label stored digests separately from a fresh physical-file check.
- Distinguish local graph source identities and active workflow state from durable runs, and explain output-list truncation.
- Keep the graph timeline reachable on short windows and show why Current workflow is unavailable when no recipe is open.
- Move the four journey controls into the top bar on wide screens while preserving their second-row layout on narrow screens; remove redundant workspace copy.

- Reverify saved plan decisions against the exact plan, required steps,
  decision, and expiry when projecting the inventory.
- Distinguish verified and blocked authority in the saved-plan list without
  changing approval or execution authority.

## Checkpoint 19 — navigable default journey

- Put Plan, Review graph, Run, and Check outcome in a prominent responsive
  navigation strip; move expert entry points behind Advanced.
- Open the saved recipe chooser from Run when no recipe is active, while keeping
  explicit approval, execution, and verification controls intact.
- Route Review graph to the current validated plan, and Run through unfinished
  plan review or its stored recipe before falling back to recipe inventory.
- Show the Planner's current review boundary and a link to the next existing
  control, without automatically saving, approving, or executing anything.
- Bound the graph canvas and timeline to the graph column, and make draggable
  graph controls track the pointer without rerendering the workflow per move.
- Make the timeline's final event reachable with its own horizontal scroll,
  navigation buttons, end padding, and room for status and labels.
- Record operator-reported WSL browser and full PostGIS acceptance. Preserve
  the unresolved high-intervention UX as a post-history integration target.

## Checkpoint 18

- Add one loopback-only launcher for the interface API and frontend.
- Keep write tools and overwrite disabled by default, with a deliberate flag
  for the existing bounded approval-gated execution path.
- Add non-mutating prerequisite and optional-service diagnostics plus clean
  coordinated shutdown.
- Preserve the CLI and externally managed Ollama, Docker, PostGIS, GeoServer,
  and Snakemake boundaries.
- Split future long-context work into governed task history and deterministic
  context assembly (Checkpoint 21), followed by the Context Curator and Intent
  Agent (Checkpoint 22), so derived memory cannot silently become authority.
- Add separate `interface-validate` and aggregate `validate` Make targets while
  preserving `make test` as the Python/offline suite.
- Treat any valid GeoServer HTTP response as service reachability during
  startup diagnostics, while leaving authenticated REST authorization to the
  existing bounded GeoServer actions.
- Launch the pinned local Vite executable as a direct child of the startup
  supervisor so shutdown signals reach the actual frontend process; report an
  unexpected clean child exit as a startup failure.

## Checkpoint 17AY

- Compile the established four-step Planner PostGIS sequence into a governed recipe.
- Dispatch typed vector load, deterministic PostGIS validation, and bounded report intent.
- Require independent validation of the database load before success and preserve immutable evidence reporting.
- Correct the repeated-export frontend contract to accept a valid existing export with `export_performed: false`.
- Record a fresh end-to-end interface acceptance run creating and validating a two-row EPSG:4326 POINT table in PostGIS before evidence, Critic, release, and export completion.

## Checkpoint 17AX

- Close the Checkpoint 17 guided-interface prototype at its safe authority boundary.
- Revalidate repeated exact Snakemake exports instead of returning a duplicate error.
- Record the simplified Checkpoint 18 product direction and advanced-mode boundary.

## Checkpoint 17AW

- Add interface preview for the existing approval-gated Snakemake export plan.
- Require confirmation of the exact export-plan digest before package creation.
- Generate and statically validate the replay package without running Snakemake
  or re-executing the recipe.

## Checkpoint 17AV

- Add deterministic recipe-run release readiness over exact recipe, approval,
  result, evidence, trace, report, Critic record, and operational history.
- Add explicit interface actions to prepare release evidence, review the exact
  candidate digest, and create an immutable authoritative release.
- Correct operational-history approval events for recipe-derived traces so
  they record a recipe digest instead of a null plan digest.

## Checkpoint 17AU

- Add explicit digest review and immutable recording for one validated Critic
  assessment.
- Rebuild deterministic evidence before recording and preserve the separate
  release boundary.

## Checkpoint 17AT

- Add an explicit, digest-bound Critic model invocation for one stored
  WorkflowTrace/report pair.
- Validate the response through existing Critic policy while keeping it in
  memory and granting no release authority.

## Checkpoint 17AP

- Keep Planner task typing responsive by debouncing graph-affecting state.
- Submit the exact current request and preserve saved-plan restoration.

## Checkpoint 17AO

- Show safe deterministic-policy findings for rejected Planner candidates.
- Offer explicit retry without returning or persisting the invalid plan.

## Checkpoint 17AN

- Add bounded project input and output-location selection to Templates and Plan.
- Bind selected input resources into Planner context without granting execution.

## Checkpoint 17AM

- Let the interface accept input/output filenames under the governed
  `data/input` and `data/output` roots while preserving explicit paths.

## Checkpoint 17AL

- Handle deliberate interface API `Ctrl+C` shutdown without a traceback.
- Document Vite development refreshes versus ordinary interface state updates.

## Checkpoint 17AK

- Restore the original task request and exact allowed-skill selection with a
  saved Planner result.
- Add an explicit append-only fresh-decision path after expired or blocked plan
  approval verification while preserving prior evidence.

## Checkpoint 17AJ

- Made the Planner-to-saved-recipe transition visible by closing competing
  overlays before opening the exact recipe inventory.

## Checkpoint 17AI

- Added a source-pinned local interface API launcher with import and route
  diagnostics.
- Documented stale-process and WSL port troubleshooting.
- Replaced misleading generic malformed-POST wording with `request payload is
  invalid`.

## Checkpoint 17AH

- Added the Planner recipe-save endpoint to the loopback POST allowlist.
- Added an HTTP route regression test and retained exact idempotent save resume.

## Checkpoint 17AF

- Added an exact SHA-256-bound handoff from newly stored Planner recipes to the
  existing saved-recipe approval workspace.
- Refresh and prioritize the matching artifact without automatically preparing
  approval or performing execution.

## Checkpoint 17AE

- Redesigned the Planner recipe compilation transition for clearer hierarchy.
- Added explicit digest review and immutable storage for Planner-derived recipe
  candidates, with server-side recompilation and authority reverification.
- Kept recipe approval and execution as separate later actions.

## Checkpoint 17AD

- Added a non-executing bridge from independently verified Planner results to
  deterministically validated governed recipe candidates.
- Required canonical `path` and `target_path` arguments for Planner-generated
  `convert_vector` steps and kept recipe review, approval, and execution as
  separate authority boundaries.

## Checkpoint 17AC

- Corrected saved-plan selection and replaced the horizontal strip with a
  compact auto-collapsing, vertically scrolling and sortable navigator.
- Added a bounded saved-plan inventory with matching decision evidence.
- Added restart-safe restoration of exact plan, prepared scope, and latest
  append-only decision while requiring fresh independent verification.
- Kept inventory and restoration read-only and non-executing.

## Checkpoint 17AB

- Rendered preview rejection locally as a large persistent `PREVIEW BLOCKED`
  result instead of an off-screen general Planner notice.
- Added a non-executing Planner envelope preview using existing Executor policy.
- Explicitly reject approved plans outside the currently supported four-step
  PostGIS vertical slice instead of presenting false execution readiness.
- Kept execution unavailable and reported the exact preview digest.

## Checkpoint 17AA

- Added visible step arguments and approval/validation flags before plan
  decisions.
- Added independent verification of immutable plan and approval evidence,
  including decision, expiry, digest, and required-step coverage.
- Kept verification non-mutating and non-executing.

## Checkpoint 17Z

- Corrected repeated reviewed-plan saves so an exact already-stored artifact
  resumes the interface flow without being overwritten.
- Added append-only approve or deny recording for exact prepared Planner-result
  requests.
- Reprepared and revalidated immutable plan evidence before recording, with
  server-derived scope and stale-request rejection.
- Prevented approval records for read-only plans and kept both decisions
  strictly separate from execution.

## Checkpoint 17Y

- Added exact, non-writing approval-request preparation for immutable Planner
  results.
- Revalidated plan identity and policy server-side and derived approval scope
  from the trusted plan rather than browser input.
- Distinguished read-only plans that require no approval from plans awaiting a
  human decision; neither path executes work.

## Checkpoint 17X

- Added explicit review and canonical SHA-256 confirmation before a Planner
  result can be stored.
- Added immutable, non-overwriting full `PlannerResult` persistence beneath the
  fixed `plans/` root with policy revalidation and symlink rejection.
- Kept plan storage separate from human approval and execution while preserving
  compatibility with the existing CLI approval loader.

## Checkpoint 17W

- Connected a new Plan workspace to the existing Planner Agent and configured
  model service rather than introducing a browser-only planning simulation.
- Added strict request and response schemas, bounded failures, and explicit
  planning-only authority with no persistence, approval, or execution.
- Added a Blueprint-style projection of the validated planner result.
- Replaced lexical Planner authority with explicit registry-verified skill
  selection and reduced the model payload to task, relevant datasets and exact
  selected-skill metadata after local-model validation exposed prompt dilution.
- Added distinct safe interface errors for invalid JSON, invalid plan schema and
  deterministic policy rejection.
- Replaced the fixed Planner checkbox grid with a scalable searchable skill
  picker, request-based recommendations, selected-skill chips and keyboard
  navigation while keeping recommendations non-authoritative.
- Documented grouped CLI-to-interface parity so remaining operational families
  can be implemented without exposing a shell or pretending unsupported
  commands are available.

## Checkpoint 17V

- Added a bounded read-only inventory of durable interface execution attempts.
- Added a top-level Runs workspace for reopening completed, failed, interrupted,
  or still-running progress after closing the browser or restarting the API.
- Persisted recipe identity and step dependencies with new attempts so the
  interface can reconstruct the exact run-specific graph without inventing
  tools or control order.
- Kept reopening strictly observational: it cannot resume, retry, approve, or
  execute a recipe.

## Checkpoint 17U-A

- Added real runner-backed live execution progress to the guided interface.
- Added digest-bound progress lookup and explicit step failure localization.
- Connected saved recipe, approval, execution, validation and evidence state to
  one live read-only workflow graph derived from the exact recipe dependencies.
- Added resumable gate navigation, separate input-data projection, corrected
  control sockets and non-overlapping governance/execution layout.
- Removed whole-graph rerendering from each approval text-field keystroke.
- Distinguished denied human authority from failed execution and added an
  explicit active-workflow exit control.
- Persisted interface execution progress atomically, classified abandoned
  running attempts as interrupted after restart, and surfaced fail-closed
  recovery guidance without automatic retry.
- Changed the denied workflow state to a red stop treatment while preserving
  its distinct governance semantics.
- Kept final success claims bound to the authoritative governed execution
  response; progress state cannot create a success claim.

All notable changes to ActionCharter will be documented in this file. The
project follows Semantic Versioning after the initial public alpha.

## [Unreleased]

- Added Checkpoint 17AS explicit digest review and immutable persistence for an
  adapted recipe-run trace and deterministic report. The service rebuilds the
  candidate before writing, rejects stale or duplicate targets, revalidates the
  stored pair, and grants no Critic, release, or execution authority.
- Corrected the Assurance workspace so its large Critic evidence header scrolls
  away with the content instead of remaining pinned over long evidence lists.
- Added minimize and restore controls to the adapted-trace review drawer while
  preserving its selected candidate and in-progress review confirmation.

- Added Checkpoint 17AR deterministic recipe-run trace adaptation previews.
  Exact recipes, approvals, evidence, steps, statuses, and durable timestamps
  must agree before the existing Critic evidence builder accepts an in-memory
  candidate. Recipe authority now has its own trace digest field and no model,
  persistent trace, Critic result, release, or execution is produced.

- Added Checkpoint 17AQ read-only Critic assurance inventory. The interface
  reuses the deterministic Critic evidence builder without calling a model,
  recording a result, creating a release, or executing work.

- Added Checkpoint 17T first governed interface execution, disabled by default,
  digest-confirmed, server-reverified, allowlisted, validated and durably evidenced.
- Exposed optional template parameters including vector `target_format`, reduced
  the interface to one active process panel, and enlarged execution artifact results.
- Added bounded, redacted per-step outcome and validation visualization to the
  completed interface run instead of showing only status and artifact paths.
- Matched optional selector styling to the existing form, added a close control
  for the complete approval flow, and tested target-format enforcement through
  the real deterministic proposal compiler.
- Reserved approval-header space so the close control cannot cover the
  `No execution` authority indicator.
- Added Checkpoint 17S exact execution-envelope previews with ordered skill,
  argument, output, validation and evidence-destination inspection while keeping
  execution unavailable.
- Added Checkpoint 17R large authority-outcome cards and independent, non-executing
  verification of immutable recipe approvals against current deterministic policy.

### Changed

- Adopted ActionCharter as the public project and distribution name.
- Broadened the public description from a GIS-only harness to a governed
  professional-tool execution architecture with GIS as its reference domain.
- Reorganized the README around the governed flow, agent authority boundaries,
  complete PostGIS lifecycle, supported environment, and newcomer quick start.
- Synchronized the project summary, architecture, runtime boundaries, current
  status, and roadmap with the completed 15A–15K implementation.

### Added

- Checkpoint 17A read-only workflow interface foundation with a blueprint-style
  connected graph, node inspector, timeline, minimap, responsive layout and a
  schema-validated sanitized demonstration fixture.
- A repository-native React, TypeScript and Vite frontend setup without the
  hosting-provider scaffold, plus a capability-expansion backlog for a governed
  pandas adapter and named external-service adapters.
- Measured graph fitting, a live pannable minimap, and switchable horizontal
  and vertical workflow layouts with a mobile-first vertical default.
- Fixed canvas controls and minimap positioning, plus repository-level ignores
  for frontend dependencies, build output, caches and test reports.
- Kept local checkpoint transfer archives and environment-specific GeoServer
  publication evidence outside version control.
- Checkpoint 17B bounded, redacted projection of one exact validated workflow
  trace into the interface graph contract, with same-origin loading, response
  limits, runtime validation and a safe demonstration fallback.
- Checkpoint 17C capped workflow catalog export and a validated read-only run
  selector that loads only task-ID-bound same-origin projections.
- Checkpoint 17D evidence-backed node inspector details with bounded aggregate
  facts, timing and safe findings, validated in both Python and the browser.
- Checkpoint 17E expandable safe evidence previews for trace, plan, approval,
  validation and artifact records, with digest display and basename-only
  artifact references.
- Checkpoint 17F trace-derived operation topology, capped safe operation names,
  recorded-order links and graph-size-driven horizontal and vertical layouts.
- Process-first node titles with embedded performer labels, a semantic minimap,
  wheel zoom with Shift-wheel horizontal navigation, and a selectable
  edge-aligned workflow timeline.
- A durable interface product-scope matrix covering planning, GIS tools,
  PostGIS lifecycle, recipes, Snakemake, skills, evidence, release and the
  existing bounded GeoServer capabilities.
- Checkpoint 17G semantic process categories separated from performer identity,
  professional category accents, ownership group frames, matching minimap
  semantics and corrected consistent node corner geometry.
- Increased semantic border, label, icon and ownership-frame contrast, added
  performer badges, and aligned each timeline status above its marker with the
  process action below.
- Separated adjacent ownership frames and changed successful timeline events
  from uniform validation green to restrained process-category accents.
- Completed the charcoal palette across navigation, headings, inspector and
  controls; added non-passive wheel zoom, empty-canvas drag panning, responsive
  inspector placement, off-white Evidence semantics and notched agent corners.
- Checkpoint 17H typed control, governance, tool, data and evidence
  connections; adjacent request and bounded input-data nodes; hollow
  triangular agent sockets and circular data/tool sockets; separate upper
  agent interaction and lower recorded-operation lanes; edge labels, legend and
  minimap connections; axis-aware shape-compatible endpoints; explicit stale
  runtime notices instead of silent demonstration fallback; and no unrecorded
  optional components.
- Simplified the minimap to thin lines and outline-only nodes, inset sockets
  above their lines, constrained the graph beneath the inspector, removed the
  extra rounded viewport border, and added draggable handles to graph controls
  and the connection legend.
- Connected Executor only to the first recorded operation and Validation only
  to the last, and exposed Snakemake only when runtime or operation metadata
  explicitly records it.
- Checkpoint 17I explicit Evidence and Proposal modes. Evidence projections
  remain immutable; Proposal mode creates a separate in-memory draft with node
  creation, deletion, field editing and orientation-aware dragging, while
  retaining no approval, tool, filesystem or execution authority.
- Checkpoint 17J bounded typed-connection editing in browser-local proposals:
  compatible source/target selection, duplicate and cycle rejection, explicit
  incident-connection deletion, and filled connected versus hollow available
  sockets. The editor still grants no persistence or execution authority.
- Added Blueprint-style press-drag-release connection wiring with a live draft
  wire, unoccupied compatible input enforcement, and bounded performer
  selection while retaining the Inspector connection controls as a fallback.
- Checkpoint 17K reuses the trusted CLI recipe-template catalog in the browser,
  validates a bounded runtime catalog projection, renders selected template
  steps and dependencies as a proposal graph, collects required parameters,
  and downloads a CLI-compatible non-executable recipe proposal. Structurally
  edited template graphs are withheld from download until a graph contract can
  represent them exactly.
- Moved template selection out of the node Inspector into a dedicated top-bar
  template workspace with explanatory workflow/recipe/skill concepts, readable
  recipe cards, included-skill and required-input summaries, and responsive
  request/parameter controls. Added the CLI/interface equivalence test strategy.
- Added a versioned Checkpoint 17L vector-conversion proposal and regression
  test as the first CLI/interface parity baseline. The baseline validates the
  trusted catalog and deterministically compiles without save, approval or
  execution authority.
- Added the Checkpoint 17M loopback-only typed interface service and a visible
  Compile proposal action. The service reuses the existing trusted catalog,
  skill registry, Pydantic proposal contract and deterministic compiler while
  withholding filesystem, shell, save, approval and execution authority.
- Added Checkpoint 17N digest-bound reviewed recipe storage. The interface
  requires a separate confirmation and save action after compilation; the
  backend recompiles, verifies the displayed recipe digest, writes immutably
  beneath the fixed recipe root, and performs no approval or execution.
- Added Checkpoint 17O read-only stored-recipe inventory, a persistent Recipes
  control, and an explicit post-save transition that preserves the success
  result until the operator chooses to continue. Inventory exposes bounded
  identity, ordered skills and gate summaries only.
- Added Checkpoint 17P read-only approval-request preparation for one exact
  stored recipe. The service rehashes the recipe, reruns deterministic policy,
  binds the required steps into a canonical request digest, and records no
  human decision or execution.
- Corrected 17P navigation by adding an explicit return from graph preview to
  template setup and automatically scrolling and focusing the prepared
  approval result in long recipe inventories.
- Promoted the prepared-only, no-decision and no-execution statement into a
  large high-contrast authority banner so the current boundary cannot be
  mistaken for a recorded approval.
- Added Checkpoint 17Q explicit append-only approve/deny recording bound to the
  exact prepared request and recipe digests. Required steps are derived
  server-side, operator text is redacted, and recording provides no execution
  authority.

- A complete governed PostGIS candidate-to-current lifecycle: bounded
  inspection, deterministic comparison and assessment, digest-bound promotion
  planning and approval, serializable execution, and independent verification.
- Governed rollback planning, separate rollback approval, serializable rollback
  execution, and independent digest-bound verification of restored state.
- A reproducible Python 3.11 Codespaces development container with Docker
  Compose access and automatic development-dependency installation.
- An Android remote-development guide covering browser-based Codespaces,
  Termux as an SSH/Git client, cost control, validation scope, and secret
  handling.
- Checkpoint 16A bounded, GET-only GeoServer inspection for one exact
  allowlisted workspace, datastore, feature type, and published layer.
- Checkpoint 16B digest-bound planning, explicit human approval, fixed-path
  activation, post-write validation, and independent verification for one
  already-configured GeoServer layer, live-validated against GeoServer 2.28.0.
- Effective-layer inspection that correctly derives omitted layer-level
  enable/advertise flags from the authoritative feature-type resource, plus
  typed compensation outcomes for failed publication validation.

## [0.9.0] - 2026-09-04

### Added

- Isolated Planner, Executor, Critic, Builder and GIS/MCP boundaries.
- Exact digest-bound approvals and deterministic validation.
- Controlled vector, raster and PostGIS skills.
- Declarative recipes and approval-gated Snakemake replay.
- Spatial-data contracts and a generated dirty-vector benchmark.
- Isolated Builder candidate testing, promotion and activation verification.
- Correlated append-only operational history.
- Immutable Critic records and authoritative workflow release packages.
- A repeatable Checkpoint 14F pilot demonstration.

## [0.8.0] - 2026-08-20

### Added

- Approval-gated reusable GIS recipes with durable execution evidence.

[Unreleased]: https://github.com/wanggiya/action-charter/compare/v0.9.0...HEAD
[0.9.0]: https://github.com/wanggiya/action-charter/compare/v0.8.0...v0.9.0
[0.8.0]: https://github.com/wanggiya/action-charter/releases/tag/v0.8.0

- Checkpoint 20: saved recipes now display independently verified exact recipe approval links and blocked decisions in the interface inventory.
- Checkpoint 20: durable interface execution attempts now record approval identity and display independently checked recipe authority at run start.
- Checkpoint 20: new interface runs persist canonical result and evidence digests; the run browser independently verifies exact durable files before presenting a linked result.
- Checkpoint 20: Critic recipe candidates now require an exact, unique run and evidence relationship; the candidate can reopen its linked run graph.
- Interface navigation: rename Review graph to Flow graph, expose it in Advanced, and clarify the graph source selector without triggering execution.
- Flow graph source selection is visible beside the graph title on desktop and mobile and can switch away from and back to the current run without resetting it.

Checkpoint 21D refresh correction: preserve task-context, Inspector and page scroll positions during checked refresh; isolate nested details toggles; add Advanced → Task history navigation. Verify by scrolling the context, refreshing, and opening/closing Source event without collapsing the outer pane.

Checkpoint 21D layout correction: move history selection/refresh controls outside the scrollable context, reserve a stable context height, and disable Inspector scroll anchoring. After this focused fix, prioritize backend task/artifact verification and reviewed context services before further interface redesign.

Graph-source header correction (v19): the screenshots identify Refresh graph sources, not Refresh checked context. Replace option-dependent flex wrapping with explicit responsive grid columns and a constrained selector. Metadata occupies a consistent second row; narrow screens use a deliberate single-column header. Validate by refreshing graph sources repeatedly with long saved names at the same window width. Backend work follows this focused correction.

Checkpoint 21E: explicit task artifact references can be independently checked against bounded current evidence bytes through a read-only API. This verifies file identity only, not semantic relationships or authority. Five history tests passed locally; full WSL suite pending. See `docs/development/checkpoints/CHECKPOINT21E.md`.

Checkpoint 21F adds read-only recorded plan/approval relationship inspection with authoritative schemas and existing approval verification. Six focused task tests passed; no execution authority is granted. Automatic reference attachment and recipe/outcome checks remain open. See `docs/development/checkpoints/CHECKPOINT21F.md`.

Checkpoint 21G links actual plan saves and approval/denial records to the active task with file-byte references. Completed artifact operations survive visible history failures. Seven focused task tests and frontend build passed locally; full WSL suite pending. See `docs/development/checkpoints/CHECKPOINT21G.md`. Recipe/outcome links remain open.

Checkpoint 21H corrects selected-skill Planner prompts, removes unconditional unrelated PostGIS instructions, includes conversion arguments, and allows one fully revalidated policy correction. 54 focused tests passed; full WSL suite and live-model check pending. See `docs/development/checkpoints/CHECKPOINT21H.md`.

Checkpoint 21I records an exact task reference after storing a reviewed Planner-derived recipe and surfaces history failures without undoing storage. 23 focused tests and frontend build passed locally; full API suite pending. Recipe semantic relationships and outcomes remain open. See `docs/development/checkpoints/CHECKPOINT21I.md`.

Checkpoint 21J checks full recipe definitions against their recorded source plans using the same backend mapping as compilation. 24 focused tests passed; full API suite pending. Outcome links remain open. Task-history discoverability is explicitly deferred to task-centered UI redesign. See `docs/development/checkpoints/CHECKPOINT21J.md`.

Checkpoint 21K links task-derived completed run result/evidence references and checks exact recorded outcome relationships without revalidating live outputs or granting authority. 25 focused tests and frontend build passed locally; full WSL suite pending. Interrupted attempts and recovery acceptance remain open. See `docs/development/checkpoints/CHECKPOINT21K.md`.

Checkpoint 21L records completed-run recipe approval references, verifies their current recipe policy/scope/expiry relationships, and separates historical identity from current permission. 26 focused tests and frontend build passed locally; full WSL API suite and recovery acceptance remain. See `docs/development/checkpoints/CHECKPOINT21L.md`.

Checkpoint 21M adds attempt/recovery task notes and a closeout acceptance checklist. 27 focused tests passed locally; full WSL API suite and deliberate end-to-end recovery acceptance remain pending. Advanced relationship graph direction is documented. Checkpoint 21 implementation is delivered for acceptance, not yet declared complete. See `docs/development/checkpoints/CHECKPOINT21M.md`.

## Checkpoint 28.2 — outcome recommendation pilot

- Group conversation switches under a gear popover, preserving their existing preference scopes.
- Record bounded private current-contract deterministic check metadata from durable runs; optional own-chat recommendations and recipe relevance tie-breaks share UI/CLI services.
- Add reset, synthetic baseline evaluation and isolation/authority regression tests. No RL training, cross-chat pooling or claimed model-quality improvement.

- Recommendation follow-up: show empty-evidence guidance while enabled; inspection completion alone is not a verified check, and empty runs no longer consume ranking inventory.

## Checkpoint 28.2 — execution paths and paired acceptance

- Run normal read-only inspection from one header Execute click; hide unnecessary Authorize while retaining strict backend review. Writes still need enabled availability and exact authorization before Execute.
- Add policy/contract/ranking rationale receipts and typed stored-observation checks.
- Add a disposable six-case paired Planner evaluation, independent result oracles and browser acceptance for both execution paths. Actual-model benefit is evaluated separately from deterministic fixtures.

- Actual-model paired evaluation exposed contradictory replies, omitted calculations and copied occupied targets. Ordinary CSV replies now use the shared typed decoder; simple two-step calculation reuse gets the existing structure guide, and explicit fresh-output requests can refresh inherited unnamed CSV targets without touching old data. Initial negative comparison results remain documented.

- Reject explicit CSV selection/filter requests reduced to repeated inspections, retain negation/clarification handling, and bind a single declared source in simple CSV/spatial guides. Focus automatic descriptive schemas without changing the operation allowlist. Fix the paired oracle to locate the producing step and record extra inspections separately.

- Final focused local-model regressions: selection, filtering and vector-to-table grouping passed independently with recommendations OFF/ON (3/3 each, one call per task). This does not demonstrate a ranking benefit; keep it experimental OFF.

## Domain knowledge design — documentation only

- Record scoped knowledge acquisition, Planner/Critic/backend responsibilities, correction and provenance, minimal frontend controls and portable method packages. Preserve the cross-chat decision gate; no runtime behavior or model weights change.
