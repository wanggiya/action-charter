# GIS demo and comparison tracker

Updated 2026-11-24. The November 29 publication target is provisional. Schedule
recording after reviewing the exported analyst report. The broader 40-task
benchmark and Vultr work follow a separate schedule.

> **2026-11-29:** first post published by the owner. The checklist below is historical; next steps are in [PHASE_2_PLAN.md — Status and next steps](PHASE_2_PLAN.md#status-and-next-steps-2026-11-29--read-first).

## Final pre-post checklist (2026-11-25)

Owner target: publish **Sunday 2026-11-29** (or schedule Monday 11-30 morning). This
list governs the remaining work; the sections below keep the detailed evidence.
**Not before the post:** 40-task benchmark, Vultr tests (but record the credit end
date), Phase 2 items, Kubernetes, new GIS operations, new architecture.

Done (agent-verified): ten-case local pilot (7 verified + reviewed, 1 timeout, 1 no
proposal, 1 declared gap; two targeted reruns passed); Boston flood-exposure analysis
matches an independent reference for all nine districts with a map in the exported
report; public road-length check (47 features) matches GDAL; GeoPackage
layer-selection interface run verified twice with the real model and "Reviewed";
X2 scorers and isolated Docker layout fixture-verified; new short README in the
working tree (not yet on `main`).

| # | Task | Owner / agent | Due | Status |
|---|---|---|---|---|
| 1 | **X1/X2 decision:** choose provider (Claude or OpenAI), exact model and spending cap so X2 can run — **or** leave external-agent numbers out of this post (recommended given time; make them post #2) | Owner | Wed 11-25 | Open |
| 2 | **Demo story:** Boston flood-exposure report (if review #3 passes) or fallback GeoPackage layer-selection demo (already verified twice) | Owner | Wed 11-25 | Open |
| 3 | **Review the exported Boston report:** leaders named; values plausible and reconciled; mapped exposure vs observed damage distinguished; CRS, units, length method and limits stated. Agent: fix only gaps the owner finds, then repeat the same brief | Owner review; agent fixes | Thu 11-26 | Open |
| 4 | **Rehearse 3× from a fresh chat**, then record a 60–90 s captioned video and 3 screenshots following the [recording sequence](GIS_DEMO_SCORECARD.md). Agent: prepare a clean demo workspace and a step list; fix rehearsal failures only | Owner records; agent prepares | Thu–Fri | Workspace prepared. One fresh-chat local-model browser run and saved PDF export verified. Owner repetitions and capture open. |
| 5 | **Secret scan of the full git history** (repository is public; never run on history): `docker run --rm -v "$PWD:/repo" zricethezav/gitleaks:latest git /repo -v`. Rotate any real key first. Agent may run it **only when the owner asks** and must not print secret values | Owner (or agent on request) | Wed 11-25 | Open |
| 6 | **Get the work onto `main`** so visitors see the new README and demo code: new branch from the current working tree (105 uncommitted files on the already-merged `feat/p2-context-knowhow`), commit, PR, CI green, merge. Never stage `data/`, `.env`, `.secrets` or outputs. Agent: prepare the file list and PR description; owner commits/pushes/merges | Owner (agent prepares) | **Fri 11-27** | Open |
| 7 | **Checks:** "ActionCharter" name search (web + USPTO); employment/IP terms if applicable; licences and attribution for the Boston layers ([rehearsal](BOSTON_FLOOD_REHEARSAL.md)). Agent: draft the licence/attribution list and a name-search summary for owner confirmation | Owner confirms; agent drafts | Fri 11-27 | Open |
| 8 | **Post text** (150–250 words): problem, verification approach, demo, honest pilot numbers and limits, repo link, one question to readers. No "first/only", no criticism of named companies, external numbers only if verified. Agent: draft; redaction review of video/screenshots (no paths, keys, `.env`, notifications) | Agent drafts; owner edits | Sat 11-28 | Open |
| 9 | Publish (or schedule) | Owner | Sun 11-29 | Open |

Optional only if time remains: one X2 run on a single case after decision #1; exclude
from the post unless finished and verified.

Agent rules for this list: follow AGENTS.md; commit locally on a task branch only if the
owner says so; no push/merge; no live databases; synthetic or public data only; update
the Status column and this tracker, put progress notes in `context/WORK_RESUME.md`.

## Analyst report acceptance before recording

The public inputs, brief and separate GIS reference are recorded in the
[Boston flood rehearsal](BOSTON_FLOOD_REHEARSAL.md).

The road-length and GeoPackage runs establish measurement and layer-selection
evidence. The following three checks are pending. Keep new architecture and
bulk skill expansion on hold during the rehearsal.

| Order | Check | Evidence to retain |
|---|---|---|
| 1 | From a fresh chat in the normal launcher, with automatic skill selection, ask which districts in one county have the most road kilometres inside mapped flood zones and which have the highest percentage exposed. Ask for a map and an explanation of the rankings. | Freeze the public road, hazard and district layers, source links, dates, licenses and brief. Save the proposed workflow, model settings, elapsed time, clarifications and manual interventions. |
| 2 | Read the downloaded report independently of the interface. It should name the leaders, explain any difference in rankings using measured values, map exposed segments, and tabulate total kilometres, exposed kilometres and exposed percentage by district. | Record CRS, units, length method, coverage limits and the distinction between mapped exposure and observed damage. Check headline values independently in QGIS or GDAL with a documented tolerance. Confirm overlapping hazard polygons count each road segment once and district totals reconcile across the same study extent. Record deterministic verification and completed Critic review separately. |
| 3 | Compare the exported report with Codex or Claude on the same brief and inputs when the chosen route is approved for those inputs. | Judge accuracy, interpretation and presentation using the same criteria. Record timing and human intervention separately. Limit conclusions to this assignment. The synthetic-only X1/X2 experiments and broader benchmark retain their own scope. |

Fixture progress: the existing line-by-region operation accepts an optional
polygon mask. It measures total and masked length in the same allocation pass,
counts overlapping mask polygons once, and exports kilometre and percentage
rankings. A synthetic workflow verified 6 m exposed out of 10 m with overlapping
mask polygons and an undefined share in a district with zero assigned length.
The report now names the leaders and uses measured denominators when the rankings
differ. The workflow graph and history include the mask as a source. Three local 4B rehearsals with synthetic inputs timed out before proposal,
including one with a short one-step prompt and constrained path fields. A minimal
Ollama request returned in about three seconds.

A captured synthetic planner request included about 10.8 KB of system text
and 5.9 KB of response schema. A shortened replay with JSON Schema returned
in 28.2 seconds (1,952 prompt tokens and 245 completion tokens) and bound the
three paths correctly, but invented optional layer names. JSON-object replays
with both prompt sizes exceeded 35 seconds. These were single trials. Fresh
exposure requests now use the shorter prompt when no prior context or reuse
source is needed, and plan validation requires each supplied path exactly once.
An updated local 4B run through conversation and read-only execution selected
all three inputs automatically and matched the synthetic reference: district A
had 4 of 5 m exposed (80%), and district B had 0 of 5 m (0%).

The Boston snapshot now has public inputs, a matching nine-district reference,
and a fresh local-model run with automatic skill selection. Exposure geometry
is retained in the durable run for the analytical report. Manual review of the
report and comparison with another agent remain pending.

Fix the first demonstrated gap and repeat the same brief. Missing measures in
the workflow point to planning or operation support. Recorded measures missing
from the download point to the exporter. Unsupported conclusions point to the
report's use of evidence. Review the resulting report before deciding to post.

| Date | Priority | Work and how to verify it | State and evidence |
|---|---|---|---|
| Nov 23 | Local comparison baseline | Account for all ten frozen GIS pilot cases. Report independently verified outputs and completed reviews separately. | **Recorded.** Local 4B run: seven verified with completed review, one timeout, one missing proposal and one declared gap. Two targeted reruns passed. [Baseline](../../benchmarks/results/gis-pilot-full-local-4b.json), [follow-up](../../benchmarks/results/gis-pilot-two-case-followup-4b.json). |
| Nov 23 | X2 scoring controls | Reopen point GeoPackages and TIFFs. Score structured inspection answers against frozen expected values. | **Fixture verified.** Controls distinguish the selected layer from a same-count decoy, reject a changed raster cell, and detect incorrect inspection claims. |
| Nov 23 | X2 first case handoff | Stage only the frozen request and synthetic GeoPackage. Record hashes outside the agent workspace and verify a returned output in a separate workspace. | **Fixture verified.** The handoff and output-check round trip pass. A separate offline Docker probe also passed. |
| Nov 24 | Public road-length analysis | Ask for a total in kilometres in the regular launcher. Independently check the clipped projected public layer with GDAL. | **Verified.** One request with the local 4B model and Execute matched the reference for 47 road features. [Reproduction and scope](TURF_COVERAGE.md#public-roads-reference). |
| Nov 24–25 | X2 external-agent run | Start with one external tool in a disposable environment. Supply only synthetic inputs and task text. Keep gold checks and owner files outside. Record tool/model/version, settings, timing, spending and every outcome. Extend to the remaining cases as scoring coverage permits. | **Pending.** No external agent result yet. Qualify the selected tool and model route, then address refusal evidence before ranking all ten. |
| Nov 24–26 | X1 synthetic API baseline | Choose one provider. Verify the approved synthetic-only route with a fake upstream, including an out-of-scope input yielding zero upstream calls. Test one GIS case before a wider run. | **Pending.** Existing mock-only broker rehearsals do not qualify remote dispatch. Provider, exact model and spending cap remain owner decisions. |
| Nov 25–26 | Real-model interface rehearsal | Use the clean GeoPackage layer-selection example. Show the plan, exact write approval, verified output and advisory review. Repeat the recording path before capturing it. | **Verified.** Two local-model browser runs verified the output. The second also displayed the final Critic state (**Reviewed**). A live outcome still is captured. Video remains pending. |
| Nov 27–28 | Demo materials and evidence review | Capture a short video and readable screenshots, update the README, review the evidence and redact the material. Label the wrong-layer control as deliberately substituted. | **Partial.** The [local scorecard and recording sequence](GIS_DEMO_SCORECARD.md) are ready. The same-count control and fixture screenshot capture passed. The README and live outcome still are ready. Video and final publication review are pending. |
| Nov 29 | Owner publication | After report acceptance, publish the GIS analysis and verification story with a reproducible scorecard and limits. Include external or API numbers only if verified. | **Pending.** Owner publishes. |
| After the post | Broader GIS benchmark and Vultr | Expand toward 40 scored tasks and compare three or four models. Follow the platform direction for the Vultr credit window. | **Deferred relative to the demo.** Track credit expiration separately. |

## X2 first case handoff

Create the package from the checkout. The destination must be new.

```bash
case_root=$(mktemp -d)
.venv/bin/python scripts/gis_external_case.py --workspace "$case_root/agent" > "$case_root/manifest.json"
```

The agent receives only `agent/`, containing `TASK.txt` and `layers.gpkg`.
Keep the manifest and scorer with the operator. The packaging command creates
files only. Before running an external tool, confirm that its disposable
environment cannot read the checkout, host home, Docker socket or scoring files.
Record the tool version, model, settings and time budget. After the tool exits,
transfer the expected output into a separate disposable scoring environment
under `data/output/points.gpkg`. Retain failures and match the score's task hash
to the manifest.

### Offline isolation rehearsal

A cached Python 3.11 slim image completed the probe on Nov 23. It ran as the
host UID/GID with a read-only root filesystem, all Linux capabilities dropped,
no new privileges, `--network=none`, and CPU, memory and process limits.
Only the synthetic input directory (read-only) and a fresh output directory
(writable) were bind-mounted. The probe read the survey layer through SQLite,
confirmed only loopback was present, and observed that the checkout, host home,
Docker socket and operator manifest were absent. Writes to the case directory
and root filesystem were rejected. The output marker reached the host.

This qualifies the offline fixture layout on the tested host. The actual
external-agent image, its authentication and model route require a separate
rehearsal. Keep access limited to the selected provider and keep any credentials
out of the case and scoring workspace. Record the exact image and route used.

## X2 artifact and inspection checks

From the project checkout, score a completed artifact in a disposable output
workspace. The expected path for this case is `data/output/points.gpkg` relative
to that workspace.

```bash
.venv/bin/python scripts/gis_external_output_check.py \
  --task gis-geopackage-select-001 --workspace /path/to/disposable-check-workspace
```

The checker reopens the specified point GeoPackage or TIFF and compares it with
frozen expectations. Capture its exit code and JSON. A verified artifact is a
partial score when checks depend on execution receipts. Apply identical checks
to both systems when comparing artifact results.

For read-only inspection, supply a workspace-root `inspection.json` with a flat
map of scalar answers. Example for a synthetic raster:

```json
{"claims":{"width":2,"height":2,"band_count":1,"crs":"EPSG:4326"}}
```

Use the named fields for the case. Report matching inspection claims separately
from verified artifacts. The no-output check covers the designated output
directory. Refusal evidence and execution receipts remain outside this protocol.
Run untrusted outputs through the checker in a separate disposable environment.
External execution isolation and the ten-task comparison remain open.
