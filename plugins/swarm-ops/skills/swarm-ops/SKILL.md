---
name: swarm-ops
description: >-
  Token-efficient and high-throughput operational playbook for multi-agent swarm
  execution across parallel worktrees, PRDs, and review gates. Use when sizing a
  swarm, choosing role-tiered worker models, structuring board handoffs,
  preventing cross-PRD file collisions, avoiding duplicate reviews, or sharing
  build caches across isolated git worktrees.
---

# Swarm Operations — Token & Speed Playbook

Use this playbook alongside multi-agent swarms (Antigravity `/swarm`, Codex, or
Claude Code agent teams) to maximize parallel throughput without burning excess
reasoning tokens, duplicate review passes, or cold worktree rebuilds.

## 1. Tier Worker Models by Role

Do not inherit `XHigh` or `High` onto every worker simply because the
coordinator runs on a frontier reasoning tier. Pin each role to the lowest tier
that meets its verification bar, always honoring explicit user model pins:

| Role | Recommended Tier | Rationale |
| --- | --- | --- |
| Stall monitor, integrator, task shepherd | `Low` (or `Medium`) | Mechanical routing, status checks, and serialized merges |
| Routine feature, UI, or test builders | `Medium` | Fast turns; still gated by independent review |
| Critical, security, architecture, or PRD authors | `High` (`XHigh` only for hard disputes) | High accuracy where early design flaws cascade |
| Independent reviewers & adjudicators | Exact user-pinned review/adjudicator models | Preserve independent verification rigor |

## 2. Size Parallelism Without Creating Queues or Collisions

1. **Map cross-PRD file collisions before fanning out:** Inspect declared target
   files across *all* active PRDs or workstreams — not just within one PRD.
   Serialize tasks that touch shared files (CI workflows, `package.json`,
   OpenAPI contracts, generated API schemas).
2. **Maintain 2–3 reviewers per 1 adjudicator:** Full code and PRD reviews
   typically take 3–7× longer than adjudication. Avoid queuing 4–5 parallel
   authors behind a single reviewer.
3. **Cap concurrent compiled-language builders at 3–5 slots:** Match host
   CPU/RAM and pre-allocated build cache slots.
4. **Retire finished workers promptly:** Once a worker's diff or document is
   committed or landed, remove it from the active roster so it stops ingesting
   subsequent shared-board traffic.

## 3. Fail-Fast, Non-Duplicative Review Gating

1. **Use one primary automated review gate:** Run your structured automated
   reviewer (reusing the same output directory across follow-up fix rounds so
   delta review engages) rather than launching both a full automated review
   pipeline *and* parallel manual angle reviewers on the same unverified head
   simultaneously.
2. **Layer extra manual angles only after pass (fail-fast):** Reserve additional
   specialist angles for `critical` or security-sensitive changes *after* the
   primary review passes.
3. **Cancel superseded reviews immediately:** As soon as any gate rejects a
   commit (`CHANGES_REQUESTED`), terminate still-running review processes for
   that superseded SHA before starting fixes.

## 4. File-by-Reference Board Discipline

Every message on a shared swarm board is read by active members on wake, so
large posts multiply input token spend by roster size.

- Keep board messages concise (`<= 2 KB`, roughly 5–10 lines).
- Write long audits, contract specs, test logs, or full review dumps to a
  scratch `.md` file and post only the verdict/summary plus the file path.
- Reference prior board posts by sequence number (`#seq`); never copy-paste one
  worker's report into another worker's handoff.

## 5. Warm Build Caches Across Parallel Worktrees

Compiling a large workspace from scratch inside every ephemeral git worktree
wastes minutes and gigabytes per task.

- **Rust:** Prefer `RUSTC_WRAPPER=sccache` globally. When `sccache` is
  unavailable, assign each concurrent builder slot its own reusable
  `CARGO_TARGET_DIR="$HOME/.cache/<project>-targets/slot-N"` (`slot-1`..`slot-4`)
  so parallel worktrees avoid Cargo lock contention while reusing warm
  incremental artifacts across waves.
- **Node / Web:** Prefer `--prefer-offline` (or a shared package-manager store)
  and avoid reinstalling unchanged dependencies per worktree.

## 6. Live Audit Checklist (Mid-Swarm Tuning)

When a running swarm feels slow or expensive, inspect in this order:

1. Check running review subprocesses for orphaned runs targeting already-rejected SHAs.
2. Check member models for mechanical roles accidentally running on `High`/`XHigh`.
3. Check board byte volume and top message lengths for >2 KB wall-of-text amplification.
4. Check reviewer queue depth vs. adjudicator idle time.
5. Check worktree build directories (`target/`, `node_modules/`) for cold rebuild churn.
