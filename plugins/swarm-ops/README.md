# Swarm Ops

Portable, harness-neutral operational playbook for running fast, token-efficient
multi-agent coding swarms across Antigravity (`/swarm`), Codex, and Claude Code.

## Included Skill

- **`swarm-ops`** ([`skills/swarm-ops/SKILL.md`](skills/swarm-ops/SKILL.md)):
  - **Role-based model tiering** — stop inheriting frontier reasoning tiers onto
    mechanical roles (`monitor`, shepherds, `integrator`) and routine builders.
  - **Collision-free parallelism & reviewer sizing** — map cross-PRD file
    overlaps before fanning out, keep 2–3 reviewers per adjudicator, cap
    compiled-language builders at 3–5 slots, and retire finished workers promptly.
  - **Fail-fast, non-duplicative review gating** — use one primary automated
    review gate with reused delta-review output directories, layer extra manual
    angles only on `critical`/security work *after* pass, and cancel in-flight
    reviews immediately once a head is rejected.
  - **File-by-reference board discipline** — keep shared board messages `<= 2 KB`
    and write bulky audits/specs/logs to scratch files referenced by path.
  - **Warm build caches across worktrees** — eliminate cold multi-gigabyte
    rebuilds with `sccache` or per-slot `CARGO_TARGET_DIR` caches and offline
    package manager flags.

## Install

- **Codex:** `codex plugin add swarm-ops@fakoli-agent-plugins`
- **Claude Code:** `claude plugin install swarm-ops@fakoli-agent-plugins`
- **Antigravity:** Install `plugins/swarm-ops` into `~/.gemini/config/plugins/swarm-ops`
