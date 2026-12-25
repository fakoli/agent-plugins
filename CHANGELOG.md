# Changelog

## [Unreleased]

### Changed

- Anvil Delivery 0.2.2 updates `$anvil-swarm` and `$anvil-continuous-delivery`
  for `anvil-rs` (`--cwd`, `--prd`, `list --waves`), adds the speed, quota, and
  reliability playbook (stacked slices, operator-neutral local-first
  `anvil-review` with enabled-harness overflow, speculative pipelining, direct
  delta commits, worker pre-submit hygiene, bounded Cargo concurrency), and adds
  safe post-campaign worktree and temp cleanup.

- Anvil Delivery 0.2.1 schedules independent swarm reviews on stable commits,
  queues specialists within host capacity and records timing and rework for
  comparison across deliveries.

- Session Improvement Loop 0.2.1 makes `$local-inference-research` consult the
  existing project tracker before searching, maintain dated decisions and
  reopening conditions, and verify decisive claim-to-source bindings.

### Added

- Swarm Ops 0.1.0 adds `$swarm-ops` for token-efficient, high-throughput
  multi-agent swarm execution across Antigravity, Codex, and Claude Code
  (role-based model tiering, cross-PRD file collision checks, 2–3:1 reviewer
  sizing, fail-fast non-duplicative review gating, file-by-reference board
  discipline, and reusable worktree build caches).

- Anvil Delivery 0.2.0 adds `$anvil-swarm` for read-only dispatch previews,
  continuous scheduling across approved PRDs, independent verification and
  optional PR delivery.
- Anvil Delivery 0.1.0 adds `$anvil-continuous-delivery` for end-to-end Anvil
  PRD Q&A, planning/scoring/splitting, zero-conflict isolated-worktree waves,
  `anvil-review` plus 3-angle adversarial reviews, active CI watching, strict
  PR closeout, and hermetic container safety.
- Product, Docs & CLI Taste 0.1.0 adds `$docs-and-cli-taste` codifying
  interactive `<cli> init` TUIs, flat onboarding, visual diagrams over ASCII
  art, spacious typography, readable API/schema docs, clean in-place revisions,
  and live MkDocs viewport checks.
- Codex Pi Coordination 0.1.0 adds a native Pi task handoff extension and an
  OpenShell runner for bounded implementation, research, review and validation.
  It records source and artifact hashes, actual verification results and managed
  cleanup; model reports remain separate from coordinator acceptance.
- Session Improvement Loop 0.2.0 adds `$local-inference-research` with benchmark
  source checklists, compact evidence records, comparison gates and an existing
  Chrome-session workflow for sources that need browser access.
