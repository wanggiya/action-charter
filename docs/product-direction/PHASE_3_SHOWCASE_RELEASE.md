# Phase 3 showcase and release preparation

The release candidate should demonstrate how ActionCharter takes a task from
source inspection through a reviewed workflow to results with reproducible
evidence. The README should explain data engineering, data science and GIS,
show one workflow, offer a tested start command, and distinguish current
capabilities from development work.

## Showcase to rehearse

The showcase will use real data and cover work beyond GIS. Dataset selection
is open. Rehearse a data engineering journey that profiles, joins and reconciles
real tables, and a data science journey that answers a substantive question
with recorded statistics, denominators and limitations. The existing verified
GeoPackage example can remain a separate GIS walkthrough.

Choose sources with suitable reuse terms and reproducible downloads. Record
versions, citations and hashes. Before recording, independently reproduce the
headline numbers and check what Studio displays, what the downloadable report
contains and what survives reopening the run. Where real data cannot be
redistributed, document how to obtain it and keep it out of release artifacts.
Use synthetic cases for sandbox and policy tests, with separate evidence labels.

## Issue scope

GitHub issues #108–#119 track P3-0 through P3-11. Older open issues
#93–#98 and #100–#102 belong to Phases 1 and 2. Reconcile their disposition
against the earlier closeout evidence separately. Carry forward an item only
when the Phase 3 plan identifies it as a dependency or an acceptance blocker.
Track release preparation under #119.

## Release checklist

- [ ] Build the Python wheel and source distribution and verify required packaged
  skills and contracts. Validate the frontend production build.
- [ ] On a clean Linux or WSL2 environment, install from the candidate materials
  and run the documented launcher. Document Python, Node, Docker and model
  prerequisites, optional database setup, and the supported scope of the
  distribution. Confirm a read-only first run and one authorized fixture write.
- [ ] Run the Phase 3 acceptance checks and record the candidate revision, model
  settings, benchmark results and known limitations. Check that the README and
  screenshot reflect the candidate.
- [ ] Prepare release notes, install and upgrade instructions, demo prompts,
  fixture licenses and checksums. Scan the candidate artifacts for credentials
  and private data. Keep fixtures and runtime state separate from distributables.
- [ ] Hand the candidate artifacts and release notes to the owner for review.
  Publication and tagging remain owner-managed.

## Owner-run Studio acceptance and monitoring

The owner must run the real workflow manually in the new Studio. A synthetic
fixture can qualify infrastructure and reopening, but is separate evidence.
For the Phase 3 journey, choose a real, repeatable data engineering or data
science task with an independently computed result. Include a reviewed Python
step for one operation the registered workflow cannot already express easily.
Record the candidate revision, source versions, model, elapsed time, manual
interventions and failed attempts.

Track one run from the dialogue through review, execution and Results:

| Check | Evidence to capture |
|---|---|
| Plan and review | Exact code, declared inputs and output contract, plan and reviewed proposal digests, human approval ID |
| Dispatch and execution | Same run and step IDs, input manifest hash, pinned worker image, visible execution status |
| Publication | Verified output hash, row count and validation result; compare the headline analytical result to an independent reference |
| Reopen and resume | Reopen the same artifact after refresh; interrupt a test run and show that verified progress is retained without repeating a completed write |
| Failure control | In a separate fixture, reject a known bad result and show the reason with no artifact published |

Results already exposes the saved approval, proposal digest, input manifest
hash, code and image identities, and artifact hash for a published Python
result. Live stage reporting and the ordinary Studio proposal-to-execution
path still require acceptance. A container indicator or graph by itself
does not identify the Phase 3 execution path.

## Product comparison

Codex already supports sandboxed execution, approvals and automation.
ActionCharter has to earn adoption on repeat data work with evidence people
can inspect and reuse. Its product hypothesis is that built-in data checks,
scoped writes and durable provenance reduce effort or catch errors that would
otherwise be missed. CSV structure verification does not prove analytical
correctness. For a join, independently check key cardinality, unmatched rows,
and denominator reconciliation.

When the planned external comparison is authorized, give the tools the same
real-data task and a known error case. Measure time to a correct result,
manual interventions, correctness and whether each detects the error.
Keep the existing comparison schedule. If the workflow shows little advantage,
evaluate making the verification service available to other agents over MCP.

### Diabetes reference for Studio acceptance

Use the same full diabetes CSV as the read-only inspection. Compute the
number of distinct nonblank patient IDs and the number of those patients
with at least one encounter whose readmission code is `<30`. The denominator
is distinct patients in this file. A local CSV reference counted 101,766
encounters, 71,518 distinct patients, and 8,834 patients with at least one
`<30` encounter. Use this task for the Python acceptance gate if the
Planner proposes the reviewed Python operation. Save the reviewed output
and reopen the same run after refresh. Keep the output to aggregate counts.
