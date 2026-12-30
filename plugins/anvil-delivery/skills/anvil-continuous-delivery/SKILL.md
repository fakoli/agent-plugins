---
name: anvil-continuous-delivery
description: >-
  Run the end-to-end continuous Anvil State RS delivery loop across PRDs and
  PRs: interactive PRD Q&A and review gates, planning and wave mapping,
  zero-conflict isolated-worktree waves, PR creation, local-first anvil-review
  plus 3-angle adversarial review, active CI watching, serialized squash-merge,
  worktree/temp cleanup, and milestone checkpoints. Use when asked to author or
  review a PRD or execute an approved Anvil PRD continuously through reviewed PRs.
---

# Anvil Continuous Delivery Workflow

Use this runbook to take an Anvil-managed project cleanly from PRD authoring through continuous, reviewed PR closeout without skipping human gates, conflict locks, verification evidence, or workspace cleanup.

## 1. Native Resume and Pre-Flight

1. Sync and inspect live repository and Anvil state from the exact checkout (`anvil-rs` ignores `ANVIL_ROOT` — always `cd` into the repo or pass `--cwd <repo>`):
   ```bash
   git status --short --branch
   git pull --ff-only
   anvil-rs --cwd <repo> status --json
   anvil-rs --cwd <repo> prd list --json
   gh pr list --state open
   ```
2. **GitHub CLI auth fallback:** If an ambient `GITHUB_TOKEN` environment variable shadows keyring `gh` authentication, prefix `gh` commands with `env -u GITHUB_TOKEN`.
3. **Respect concurrent sessions:** Never touch another session's active claim, active worktree, or unrelated PRD unless explicitly asked.
4. **Never assume in-repo `.anvil-rs/`:** Let `anvil-rs` resolve the active workspace path (default `~/.anvil-rs/workspaces/<key>/.anvil-rs`). Never read, write, or lock legacy Python `~/.anvil` or `.anvil`.

## 2. Phase A — PRD Authoring, Q&A, and Review Gate

*(Skip if the target PRD is already `approved` with `ready` tasks.)*

1. Author or revise the PRD Markdown file. Keep public repository PRDs free of personal paths, private repository names, private hostnames, tailnet addresses, and secrets.
2. Run `anvil-rs --cwd <repo> prd parse --prd <PRD_ID>` and `anvil-rs --cwd <repo> prd show --prd <PRD_ID> --json`.
3. Walk every open decision / `## Open Questions` item interactively with the user (using the harness Q&A tool if available, or concise multiple-choice questions with a recommended option first).
4. Reconcile answers directly into the PRD prose so zero contradictions remain, and re-run `prd parse` and `prd show` to confirm `0` open decisions remain.
5. **Hard human gate:** Never run `anvil-rs prd approve --prd <PRD_ID>` without explicit user authorization for that specific PRD.

## 3. Phase B — Planning and Wave Mapping

*(Skip if tasks are already planned and ready.)*

1. Run `anvil-rs --cwd <repo> plan --prd <PRD_ID>`.
2. Query `anvil-rs --cwd <repo> list --waves --prd <PRD_ID> --json` (or `list --prd <PRD_ID> --json`) and partition unblocked tasks into **zero-conflict parallel waves** using dependencies and file overlaps.
   - Prefer stacked cohesive PR slices when `list --waves` recommends stacking rather than one PR per micro-task.
   - **Never infer `--force`:** Respect Anvil conflict locks; serialize tasks that share files or crates.

## 4. Phase C — Continuous Wave Execution and PR Closeout Loop

Repeat wave-by-wave until the target PRD reaches `100%` done:

### Step 1: Claim and Isolated Worktree
1. Run `anvil-rs --cwd <repo> claim <PRD:TASK>` and read both `anvil-rs --cwd <repo> packet <PRD:TASK>` and the PRD.
2. Work only in the assigned isolated worktree off fresh `origin/main` (or `git worktree add -b feat/<tag> <wt-path> origin/main`). Never edit the primary `main` checkout directly.

### Step 2: TDD, Clean-Copy Pre-Check, Commit, and PR Creation
1. Implement with TDD and run the work packet's exact literal verification commands locally (or via `anvil-rs --cwd <repo> submit <PRD:TASK> --check-only`) until green. Verify clean-copy tests do not rely on untracked files or pre-built binaries.
2. Check the diff for `localhost`, personal paths, private hostnames/repos, hardcoded crate counts, and uncommitted generated build artifacts (e.g., `dist/` rebuilds when frontend or contract files changed).
3. **Commit all changes first**, push the branch, and open a PR (`gh pr create ...`).
4. Run `anvil-rs --cwd <repo> submit <PRD:TASK>` (using `--wait`, `--fresh`, or `--add-check` as needed) — committing and pre-checking first prevents `uncommitted_changes` refusals and 3-strike `blocked` auto-gates.

### Step 3: Adversarial Review Gate (`anvil-review` + 3 Angles)
Authors are never independent reviewers. Every PR requires:
1. **`anvil-review`** against the PR branch with `*_API_KEY` env vars stripped, honoring `~/.config/anvil-review/config.toml` (do **not** pass `--no-user-config` and do **not** bypass `disabled_harnesses`):
   ```bash
   env -u ANTHROPIC_API_KEY -u OPENAI_API_KEY -u OPENROUTER_API_KEY -u GEMINI_API_KEY \
     anvil-review run \
     --repo <worktree> --base origin/main --head HEAD \
     --tier <auto|light|standard|deep> \
     --out <case-dir> --json
   ```
   - Let operator defaults drive primary, independent adjudicator, `fallback_harness`, and `disabled_harnesses` (check `anvil-review harnesses --json` for `"disabled": true`).
   - Always reuse the same `--out` directory without `--fresh` and push **direct commits (no force-push)** across Round 2+ deltas.
   - Only when multiple PRs queue simultaneously behind single-GPU local serialization, burst overflow concurrent PR reviews onto enabled subscription harnesses with `--concurrency-preset parallel` (never bypass `disabled_harnesses`).
2. **Three distinct independent review angles** recorded on the PR for whole-task acceptance:
   - **Angle 1 (`verifier`):** Check affected behavior during repairs. For final approval, verify the build, lint, full tests, live CLI/E2E/container checks, policy guards and public-safe hygiene.
   - **Angle 2 (`rev-security`):** Auth, injection/SSRF/CSRF, symlink/TOCTOU/lock safety, concurrency, crash recovery, and secret hygiene.
   - **Angle 3 (`rev-design`):** PRD/API contract fidelity, schema/replay parity, architecture cleanliness, and acceptance criteria coverage.
3. A blocking finding (`MUST FIX` or `Request Changes`) holds the merge. Use the following workflow for review fixes.

#### Group fixes by reviewed commit

- **Collect findings.** Record reports as they arrive. Let reviews and checks
  already running on that commit finish. Combine duplicates and track each
  distinct issue to a fix or an authorized disposition. Address confirmed
  security or data-loss risks immediately. Retry missing or timed-out reviews
  before accepting the candidate.
- **Test each repair.** Reproduce the failure and run the regression test and
  checks for affected behavior. Group related fixes into one direct commit
  where claims permit. Request fresh review of the combined head once per
  round. Keep required task checks, submission evidence and CI on schedule.
  Focused tests alone cannot authorize a merge.
- **Qualify the final candidate.** Once focused tests pass and no actionable
  findings remain, run the full suite and required platform and end-to-end
  checks once on the combined commit. Run any checks needed for review early.
  Give the verifier the results before final sign-off. Reuse a passing check
  only if the gate allows it and the commit, base, inputs and environment match.
- **Recheck late findings.** If a finding still applies, resolve it before
  merging. A changed head requires fresh qualification, Anvil Review approval,
  all three independent passes and required CI on the new SHA. Recheck affected
  evidence and reviews if the base or inputs change. Keep all owner gates.

### Step 4: Active CI Watch, Serialized Merge, and Strict Closeout
Use one serialized merge shepherd to prevent `main` races:
1. Actively watch CI with `gh run watch <run_id> --exit-status` (or `gh pr checks <N> --watch`) instead of parking passively. If an unrelated CI runner timing flake occurs, rerun `--failed` without weakening thresholds.
2. Once **clean `anvil-review` (`Approve`) + 3/3 review `PASS` + all required CI jobs GREEN**:
   - Squash-merge: `gh pr merge <N> --squash --delete-branch`
   - Fast-forward primary checkout (`git pull --ff-only origin main`), remove the temporary worktree (`git worktree remove <wt-path>`), and verify post-merge state.
   - Close the task with `anvil-rs --cwd <repo> apply <PRD:TASK>` citing PR #, commit SHA, and reviewer verdicts (when authorized for autonomous execution of this PRD).
3. Immediately dispatch the next unblocked zero-conflict wave.

## 5. Operational Guardrails and Cleanup

- **Hermetic Container Safety:** Never mount host `$HOME`, `~/.anvil`, `~/.anvil-rs`, or live repository checkouts into Docker or Podman test/acceptance containers. Always run `--rm`, non-root, container-local ephemeral state, and verify `0` lingering containers afterward.
- **Multi-Agent Model and Quota Discipline (when orchestrating parallel workers):**
  - Verify real provider availability before dispatching waves; if a provider returns `429` despite nominal quota display, keep workers on the healthy provider and instruct them not to self-switch back.
  - Right-size reasoning tiers (`high` for core implementation and security reviews, `medium` for verification/docs/CI/merge shepherd, `low` for stall monitors) so long multi-PR campaigns finish within budget.
- **Post-Campaign Worktree & Temp Cleanup (PRD Closeout):**
  - Rust task worktrees accumulate multi-GB Cargo `target/` directories quickly. Once `active_claim_count == 0`, `0` open PRs exist, and all work is squash-merged on `origin/main`:
    1. Confirm each completed worktree under `<repo>.anvil-rs-worktrees/*` is completely clean — including untracked files (`test -z "$(git -C "$d" status --porcelain)"`, which already ignores gitignored `target/` build output) — and has no unmerged commits before removing it with `git worktree remove "$d"` (avoid `--force`), removing the empty parent dir, and running `git worktree prune`.
    2. Delete only local `agent/*` branches confirmed as merged into `origin/main` and owned by the completed campaign (e.g., match branch names from merged PRs or use `git branch -d <branch>` — never pipe all `refs/heads/agent/` refs into `git branch -D`).
    3. Clean only stale temp directories owned by the current user and not in use by any active session or process (e.g., pass `-user "$(id -u)" -mmin +60` to `find /tmp -maxdepth 1 -type d -name '.tmp*.anvil-rs-worktrees'`, or remove only the exact temp/review directories created by this campaign) — never run broad `rm -rf /tmp/*anvil*`, which hits active `systemd-private-*anvil*` directories.
    4. Run `anvil-rs --cwd <repo> doctor --json` and confirm `ok: true` and `healthy: true`.
- **Milestone Checkpoint:**
  - Verify `origin/main` push CI is green, `0` open PRs, and sibling PRDs untouched.
  - If a persistent memory tool is configured (such as Hindsight), retain a concise milestone summary (final commit SHA, PR range, CI run ID, and remaining open PRDs), then stop with a structured report.
