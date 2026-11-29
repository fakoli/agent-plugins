# Parallel Pi Batch Contract

## Batch manifest (`version: 1`)

```json
{
  "version": 1,
  "batch_id": "model-comparison-01",
  "backend": "local",
  "concurrency": 4,
  "defaults": {
    "repository": "/path/to/repo",
    "revision": "HEAD",
    "wall_seconds": 300,
    "max_tool_calls": 40,
    "max_turns": 32,
    "run_options": {
      "provider": "configured-provider",
      "model": "exact-model-id",
      "thinking": "low"
    }
  },
  "tasks": [
    {
      "worker_id": "candidate-a",
      "task_id": "bench:a",
      "kind": "implementation",
      "instructions": "Fix edge case in parser.py and return handoff.",
      "writable_paths": ["parser.py"],
      "checks": [
        {
          "name": "unit-tests",
          "argv": ["python3", "-m", "pytest", "-q"],
          "timeout_seconds": 60
        }
      ]
    },
    {
      "worker_id": "candidate-b",
      "task_id": "bench:b",
      "kind": "implementation",
      "instructions": "Fix edge case in parser.py and return handoff.",
      "writable_paths": ["parser.py"],
      "run_options": {
        "provider": "other-provider",
        "model": "other-model-id",
        "thinking": "medium"
      },
      "checks": [
        {
          "name": "unit-tests",
          "argv": ["python3", "-m", "pytest", "-q"],
          "timeout_seconds": 60
        }
      ]
    }
  ]
}
```

## Outputs

Under `--output <dir>`:

- `plan.json` — validated dispatch plan written before any worker starts.
- `summary.json` — aggregate counts (`total_workers`, `passed_workers`, `failed_workers`, `timed_out_workers`, `all_passed`) and per-worker verdicts.
- `workers/<worker_id>/receipt.json` — full per-worker receipt (exit status, changed files, check results, handoff summary, log paths).
- `workers/<worker_id>/workspace/` — isolated workspace snapshot (in `local` backend).
- `workers/<worker_id>/results/` — `pi-events.jsonl`, `stderr.log`, `model-report.json` + `extension-events.jsonl` (when `coordination.js` is active), and `checks/*.log`.

## Exit codes

- `0`: all workers passed (or `--dry-run` / `discover` succeeded).
- `1`: at least one worker failed, timed out, or violated `writable_paths`.
- `2`: input, profile pool, or admission validation error (nothing launched).
