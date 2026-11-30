# Platform direction: verification layer, workers, external models, Kubernetes

Date: 2026-11-23. Decided by the project owner.

Decision:
- Positioning: governed agents for data operations that plan, run and prove work on
  databases and spatial data. Compete on verification, authorization, egress control,
  audit and unattended operation, not on breadth of hand-written operations.
- Personal edition: single agent by default. Platform edition: multi-agent services on
  server, Docker Compose first, then Kubernetes (Phase 7).
- One control layer, several worker kinds: typed operations (now), own sandbox code
  (Phase 3), external agents such as Codex/Claude Code in isolated containers (Phase 6).
  Nothing is promoted without our independent checks.
- Before Phase 3: Claude and/or OpenAI API models via provider profiles (one vendor at a
  time by default), synthetic/public data only, spending caps — a bounded exception to
  the 2026-11-06 cloud-model deferral. External-agent check experiment for the first
  post (still due by 2026-11-29).
- Vultr credit month: private-cloud vLLM model, gateway, optional k3s prototype; synthetic
  data, owner-IP firewall, spending cap, full teardown.

Details: [PLATFORM_DIRECTION.md](../product-direction/PLATFORM_DIRECTION.md).
