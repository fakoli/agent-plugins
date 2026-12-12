---
name: anvil-continuous-delivery
description: >-
  Run the end-to-end continuous Anvil delivery loop across PRDs and PRs:
  interactive PRD Q&A and review gates, planning/scoring/splitting, zero-conflict
  isolated-worktree waves, PR creation, anvil-review plus 3-angle adversarial
  review, active CI watching, serialized squash-merge and strict approval, and
  milestone checkpoints. Use when asked to author or review a PRD or execute an
  approved Anvil PRD continuously through reviewed PRs.
---

# Anvil Continuous Delivery Workflow

Use this runbook to take an Anvil-managed project cleanly from PRD authoring through continuous, reviewed PR closeout without skipping human gates, conflict locks, or verification evidence.

## 1. Native Resume and Pre-Flight

1. Sync and inspect live repository and Anvil state before taking action:
   ```bash
   git status --short --branch
   git pull --ff-only
   anvil status --json
   anvil prd list --json
   gh pr list --state open
   ```
2. **GitHub CLI auth fallback:** If an ambient `GITHUB_TOKEN` environment variable shadows keyring `gh` authentication, prefix `gh` commands with `env -u GITHUB_TOKEN`.
3. **Respect concurrent sessions:** Never touch another session's active claim, active worktree, or unrelated PRD unless explicitly asked.
4. **Never assume in-repo `.anvil/`:** Let `anvil` resolve the active workspace path (default `~/.anvil/workspaces/<key>/.anvil`).

## 2. Phase A — PRD Authoring, Q&A, and Review Gate

*(Skip if the target PRD is already `approved` with `ready` tasks.)*

1. Resolve the authoritative PRD filename via `anvil prd source-name --prd <PRD_ID> --json` and author or revise at `<state_path>/<relative_name>`. Keep public repository PRDs free of personal paths, private repository names, private hostnames, and secrets.
2. Run `anvil prd parse --prd <PRD_ID>` and `anvil prd find-decisions --prd <PRD_ID> --json`.
3. Walk every open `[NEEDS DECISION]` or `## Open Questions` item interactively with the user (using the harness Q&A tool if available, or concise multiple-choice questions with a recommended option first).
4. Apply answers with `anvil prd resolve-decision --prd <PRD_ID> ...`, reconcile PRD prose so zero contradictions remain, and confirm `find-decisions` returns `0` open items.
5. Run `anvil prd parse --prd <PRD_ID>`, `anvil prd assess --prd <PRD_ID> --json` (resolve until `0` errors and `0` warnings), and `anvil prd review --prd <PRD_ID>`.
6. **Hard human gate:** Stop at `reviewed`. Never execute `anvil prd review --approve --prd <PRD_ID>` without explicit user authorization for that specific PRD.

## 3. Phase B — Planning, Scoring, Splitting, and Wave Mapping

*(Skip if tasks are already scored and `ready`.)*

1. Run `anvil plan --prd <PRD_ID> --no-llm` and `anvil score --prd <PRD_ID>`.
2. If `expansion_queue` is non-empty or any task has `complexity > 2` or more than `4` likely files, split it cleanly into focused leaf tasks before promoting.
3. Promote tasks with `anvil review tasks --prd <PRD_ID>`.
4. Query `anvil list --prd <PRD_ID> --json` and partition unblocked tasks into **zero-conflict parallel waves** using `dependencies` and `conflict_groups`.
   - **Never infer `--force`:** Respect Anvil conflict locks; serialize tasks that share files or conflict groups.

## 4. Phase C — Continuous Wave Execution and PR Closeout Loop

Repeat wave-by-wave until the target PRD reaches `100%` done:

### Step 1: Claim and Isolated Worktree
1. Run `anvil claim <PRD:TASK>` and read both `anvil packet <PRD:TASK>` and the PRD.
2. Create an isolated git worktree off fresh `origin/main` (`git worktree add -b feat/<tag> <wt-path> origin/main`). Never edit the primary `main` checkout directly.

### Step 2: TDD, Literal Verification, and PR Creation
1. Implement with TDD and run the work packet's **exact literal verification commands** (so Anvil's strict evidence gate captures every required proof) plus repository formatting, lint, and full test gates.
2. Push the branch and open a PR (`gh pr create ...`).
3. Submit evidence with `anvil submit <PRD:TASK> --commands ... --files-changed ...` and confirm `evidence_gate.passed == true`, `outside_scope_count == 0`, and `changed_not_reported_count == 0`.

### Step 3: Adversarial Review Gate (`anvil-review` + 3 Angles)
Authors are never independent reviewers. Every PR requires:
1. **`anvil-review`** against the PR diff or branch (using direct CLI or in-session host delegation per the `anvil-review` skill).
2. **Three distinct independent review angles** recorded on the PR:
   - **Angle 1 (`verifier`):** Build, lint, full tests, live CLI/E2E/container checks, policy guards, and public-safe hygiene.
   - **Angle 2 (`rev-security`):** Auth, injection/SSRF/CSRF, symlink/TOCTOU/lock safety, concurrency, crash recovery, and secret hygiene.
   - **Angle 3 (`rev-design`):** PRD/API contract fidelity, schema/replay parity, architecture cleanliness, and acceptance criteria coverage.
3. Any blocking finding (`MUST FIX` or `Request Changes`) fails the gate: fix in the worktree, push, re-verify, and obtain explicit `PASS` or `Approve` from all blocking reviewers before merge.

### Step 4: Active CI Watch, Serialized Merge, and Strict Closeout
Use one serialized merge shepherd to prevent `main` races:
1. Actively watch CI with `gh run watch <run_id> --exit-status` instead of parking passively on an in-progress run. If an unrelated CI runner timing flake occurs, rerun `--failed` without weakening SLO thresholds.
2. Once **3/3 review `PASS` + clean `anvil-review` + all CI jobs GREEN**:
   - Squash-merge: `gh pr merge <N> --squash --delete-branch`
   - Fast-forward primary checkout (`git pull --ff-only`), remove the temporary worktree (`git worktree remove <wt-path>`), and verify clean post-merge checks.
   - Close the task with strict Anvil approval (`anvil apply <PRD:TASK> --approve` citing PR #, commit SHA, and all reviewer verdicts — only when the user explicitly authorized autonomous execution of this PRD).
3. Immediately dispatch the next unblocked zero-conflict wave.

## 5. Operational Guardrails

- **Hermetic Container Safety:** Never mount host `$HOME`, `~/.anvil`, `~/.anvil-rs`, or live repository checkouts into Docker or Podman test/acceptance containers. Always run `--rm`, non-root, container-local ephemeral state, and verify `0` lingering containers afterward.
- **Multi-Agent Model and Quota Discipline (when orchestrating parallel workers):**
  - Verify real provider availability before dispatching waves; if a provider returns `429` despite nominal quota display, keep workers on the healthy provider and instruct them not to self-switch back.
  - Right-size reasoning tiers (`high` for core implementation and security reviews, `medium` for verification/docs/CI/merge shepherd, `low` for stall monitors) so long multi-PR campaigns finish within budget.
- **PRD Closeout and Milestone Checkpoint:**
  - When the target PRD reaches `100%` done, verify `origin/main` push CI is 100% green, `0` open PRs, `0` lingering worktrees or containers, and sibling PRDs untouched.
  - If a persistent memory/checkpoint tool is configured (such as Hindsight), retain a concise milestone summary (final commit SHA, PR range, CI run ID, and remaining open PRDs), then stop cleanly with a structured report.
