---
name: pi-parallel-test
description: Launch multiple bounded Pi agents in parallel for testing — model bake-offs, replica consistency and stress checks, parallel reviews, or multi-task test waves — across either isolated local Pi workspaces (Linux, macOS, Windows) or an NVIDIA OpenShell sandbox pool. Use when asked to fan out multiple Pi workers, test behavior across concurrent Pi agents, compare models with Pi, or run parallel Pi test batches from Antigravity, Codex, or Claude Code.
---

# Parallel Pi Testing (`fanout.py`)

Resolve `PLUGIN_ROOT` from the host-provided `PLUGIN_ROOT` / `CLAUDE_PLUGIN_ROOT`, or relative to this loaded skill (`../..`). Do not assume the current directory is the plugin install root.

For reusable names, live questions or continuity across Codex sessions, follow
[Named workers](../codex-pi-coordination/references/named-workers.md). That
Linux workflow uses a separate private registry and the native Pi RPC runner.

For one-shot batches, use `scripts/fanout.py` (stdlib-only Python 3.10+) to launch **multiple isolated Pi agents concurrently** with explicit budgets, clean workspace isolation, post-handoff verification checks, and per-worker JSON receipts.

## 1. Discover available backends on this host

```bash
python3 "${PLUGIN_ROOT}/scripts/fanout.py" discover
```

On Windows, use `python "${PLUGIN_ROOT}/scripts/fanout.py" discover`.

- **`local` backend** (Linux, macOS, Windows): spawns up to `--concurrency K` local `pi` workers. Each worker runs in its own isolated directory (`<output>/workers/<worker_id>/workspace`) created either empty or via `git archive <revision>` — your repository working tree is never mutated. By default, each worker loads `extensions/coordination.js` to enforce `writable_paths`, tool allowlists, turn/tool budgets, and structured `coordination_handoff`.
- **`openshell` backend** (Linux hosts with NVIDIA OpenShell): fans out across a pool of **distinct** OpenShell profiles (`--profiles p1.json p2.json` or `--profile-dir <dir>`), refusing duplicate `sandbox_name`/`sandbox_id` entries and protected sandboxes. Each worker delegates to `scripts/coordinate.py run` with exclusive sandbox locking.

## 2. Dry-run first, then execute

Read [the batch manifest contract](references/batch-contract.md) for schema details. Always pass a fresh `--output` directory (existing non-empty directories are refused).

### A. Clone one task across N parallel Pi replicas (consistency / stress / contention testing)

```bash
python3 "${PLUGIN_ROOT}/scripts/fanout.py" run \
  --task /tmp/test-task.json \
  --replicas 4 \
  --concurrency 4 \
  --backend local \
  --output /tmp/pi-fanout-run-01 \
  --dry-run
```

Remove `--dry-run` once the plan looks right.

### B. Run a multi-task batch (model bake-off, multi-angle review, or parallel test wave)

```bash
python3 "${PLUGIN_ROOT}/scripts/fanout.py" run /tmp/batch.json \
  --output /tmp/pi-batch-01
```

### C. Fan out across an OpenShell sandbox pool

```bash
python3 "${PLUGIN_ROOT}/scripts/fanout.py" run /tmp/batch.json \
  --backend openshell \
  --profiles /path/to/sandbox-a.json /path/to/sandbox-b.json \
  --concurrency 2 \
  --output /tmp/pi-openshell-batch-01
```

## 3. Rules & safety invariants

- **Never reuse a live protected sandbox** (such as a durable agent sandbox). Pool profiles must point exclusively to disposable sandboxes.
- **Explicit model selection only.** Pass `--provider <p> --model <m>` (paired) and/or `--thinking <level>` — never `auto`, `dynamic`, or `default`. Omit them to inherit the runtime's configured default.
- **Keep checks independent.** By default, Pi workers have no shell tool; declare verification commands as `checks` argv arrays so the coordinator executes them once after handoff and records actual exit codes and logs. Pass `--allow-bash` only when the test specifically requires Pi to invoke shell tools directly (this disables `coordination.js`).
- **Inspect `summary.json` and per-worker `receipt.json`** before reporting results: report `passed_workers / total_workers`, exact `status` values (`ok`, `checks_failed`, `scope_violation`, `timeout`, `missing_handoff`, `pi_error`), changed files, and elapsed time.
