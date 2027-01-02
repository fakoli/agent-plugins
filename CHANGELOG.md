# Changelog

## [Unreleased]

### Changed

- Anvil Delivery 0.2.3 groups review findings by commit in
  `$anvil-continuous-delivery`, runs focused checks between fixes and reserves
  full qualification for the combined candidate. Required checks and independent
  approvals still apply.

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

- Interactive Teacher 0.1.0 decomposes primary-source research into paced interactive HTML classrooms across 5 visual styles, with progressive-disclosure CLI scaffolding, dual-track sentence-synced voiceover (OpenAI-compatible TTS, edge-tts, or offline browser fallback), and deterministic HTML/JS validation.
- Review Repeatability 0.1.0 compares findings and time to verdict across
  reviews of one change. It includes a synthetic example and an offline HTML report.
- Codex Board coordinates local Pi workers and independent verification for
  approved Anvil plans. The Codex catalog pins the canonical Git source.
- Codex Pi Coordination 0.5.0 adds named local Pi RPC workers for Linux.
  Roles carry across Codex sessions and projects. Each checkout has separate
  workspaces, context, permissions and conversations. Workers close at completion
  unless retained for a follow-up, with a five-minute default idle limit.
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
