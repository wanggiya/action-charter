# Workflow runtime abilities that preserve proof

Date: 2026-11-21. Decided by the project owner.

Decision: build workflow graph, resume, streaming and observation in ActionCharter's
own form — graph = authorization (declared deterministic branches only), verified
resume from the last verified step, streaming for display only, content-free run
timeline with opt-in export under the egress rules. Timing: P2-O (timeline + progress
events) after the first post; verified resume, mid-run approval pause, live graph
status and branches in Phase 3; streamed text in Phase 5; restart resume and
OpenTelemetry export in Phase 7.

Details: [WORKFLOW_RUNTIME.md](../product-direction/WORKFLOW_RUNTIME.md).
