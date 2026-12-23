# Phase 3 qualification record

**Status: engineering milestone closed upon merge of this record.** The owner
approved carrying outstanding release qualification forward. The
implementation is integrated at `2a7ff8c`
through PRs #121 and #122. This record tracks release acceptance against
the [Phase 3 exit criteria](product-direction/PHASE_3_PLAN.md#6-phase-3-exit-criteria-measurable).

| Gate | State | Evidence and remaining work |
|---|---|---|
| Runtime decision | Passed | Fresh Docker runc per job is the laptop choice. [Lifecycle decision](decisions/2026-12-04-sandbox-lifecycle.md) |
| Docker boundary matrix | Partial | The real Docker fixture verified read-only mounts, root and scratch protections, loopback-only interfaces, configured resource limits, scoped artifact reads, rejection of invalid and oversized output, and cleanup after failure and timeout. Complete the remaining matrix before claiming full qualification. |
| Real-model code and benchmark v2 | Partial | Local qwen3:4b-instruct proposed a running total. The reviewed step produced the independently expected CSV values 4, 11, and 20 in Docker. The group-C target and the new boundary and resume benchmark results remain open. |
| Verified resume | Partial | Python-only continuation, mismatched evidence checks and duplicate dispatch rejection passed fixture checks. A completed real-model run was verified after its write session ended. The retained interruption-and-resume journey is still due. |
| Document corpus | Deferred | The owner moved the corpus, document benchmark group D, and mixed registered-operation/Python resume to Phase 4. |
| Retained Studio and CLI journey | Partial | Fixture-backed Studio reload and CSV download passed. The real-model synthetic run passed verified CLI readback. The owner real-data journey must cover review, result verification, reopening and recovery. [Studio acceptance steps and reference counts](product-direction/PHASE_3_SHOWCASE_RELEASE.md#diabetes-reference-for-studio-acceptance) |
| Regression | Passed | The integration candidate passed 3,393 Python tests, frontend typecheck and build, compatibility and strict layering. GitHub checks passed on both integration PRs. The real-model v1 rerun retained all 17 Phase 2 passes. |
| Laptop resources | Partial | Two fresh workers completed together on a 20,000-row synthetic profile. Realistic model and data load still needs a qualified concurrency limit. |
| Release rehearsal | Open | Complete the install, launcher and artifact checks against the selected revision. [Release checklist](product-direction/PHASE_3_SHOWCASE_RELEASE.md#release-checklist) |

Local evidence is under `tmp/p3-qualification/`. The authoritative
real-model v1 result includes 17 passes, two check failures, four
timeouts, one skip and three unsupported cases. The Docker fixture and
Chromium fixture results qualify their stated paths. The owner acceptance
run and benchmark v2 require their own records before release.

## Carried-forward release qualification

Before release, complete the Docker boundary matrix, benchmark v2 groups
C, B and R, the retained interruption-and-resume journey, realistic laptop
concurrency measurement, and the owner real-data Studio and launcher
rehearsal. Corpus and mixed-workflow resume are Phase 4 development scope.
