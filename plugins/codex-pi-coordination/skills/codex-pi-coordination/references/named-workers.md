# Named Pi workers

Resolve `../../scripts/workers.py` relative to the loaded coordination skill
directory. Use that absolute script path wherever these examples say
`pi-workers`. The package also exposes that command on PATH when installed
with its bin entry. Run in the target checkout or pass `--project DIR` before
the subcommand. Never run from the plugin directory to work on a different repo.

## Start a task

```sh
pi-workers capabilities
pi-workers roles
pi-workers list
pi-workers bind reviewer --context src/parser.py --tools read
pi-workers run reviewer "Review the parser's handling of empty fields."
```

For a name already bound here, use `show NAME` to check its role, commit,
permissions, workspace, state and session ID. A matching `bind` keeps previous
work. To update inputs or permissions, finish or close the worker, then use
`bind --fresh NAME` with the complete new scope. The previous directory stays
on disk. Always inspect pending edits before switching.

## Match the assignment

| Name | Kind | Thinking | Pi window | Suggested use |
| --- | --- | --- | ---: | --- |
| `implementer` | implementation | medium | 131072 | Small, reviewable source changes |
| `reviewer` | review | medium | 131072 | Defects with file and line evidence |
| `tester` | validation | low | 65536 | Focused regression tests |
| `researcher` | research | medium | 262144 | Compare supplied sources and gaps |

Use `define NAME "role"` to save a reusable name. Pick the preset with
`--kind`. Keep shared instructions free of project data. Both `define` and
`bind` accept these controls. Project values override role defaults.

- Select `--model anvil/llm.primary` or another exact approved alias listed by
  `capabilities`. Use the first approved model by default. Check live route
  readiness separately. An alias alone cannot prove the physical model.
  Stop on a redirect, clamped setting or missing capability.
- Use `--thinking low` for mechanical edits, medium for ordinary development
  and a supported higher level for subtle logic or concurrency. Size
  `--context-window` for the prompt, relevant files, tool results and answer.
  Use 32768–65536 tokens for a small task and increase for larger inputs.
  Pi receives this window and an output limit of at most half the window.
  The server retains its own limits.
- Use `--prompt` for durable system instructions. Put the goal, constraints,
  checks and deliverable in the run message. Stage exact regular files with
  repeated `--context FILE` from `--revision REV` (default Git HEAD). The
  worker reads them on demand. Omit credentials and unrelated material.
  Uncommitted changes stay in the checkout.
- Grant the smallest `--tools` set. Use `none` for text only, `read` for
  review, or add `ask_codex` for questions. By default workers have
  `read,ask_codex`. Exact `--write FILE` paths also enable `edit,write` for
  implementation and validation. Include the matching `--context FILE` for
  existing files. Shell and MCP tools stay disabled.

```sh
pi-workers define parser "Maintain parser behavior" --thinking low --context-window 65536
pi-workers bind parser --context src/parser.py --write src/parser.py --prompt "Keep the API stable."
pi-workers bind tester --context src/parser.py --write tests/test_empty.py
pi-workers run parser "Fix empty fields." tester "Write tests for empty fields."
```

## Interact and finish

Each pair in `run` gets its own Pi process. Use distinct names per invocation.
Run separate invocations concurrently for different projects. Each Git
checkout root or non-Git working directory has its own name bindings.
Use `--json list --all` for a cross-project roster without prompts or answers.

- `run --more NAME "step"` retains a conversation only for an expected
  follow-up. Reuse with `run NAME "final step"`. A normal assignment closes
  after the queue drains. End an unused idle conversation with `close NAME`.
- `show NAME` exposes a waiting question. Use `reply NAME QUESTION_ID "answer"`.
  A reply may return another question. Resolve routine decisions yourself.
  Keep active work and unanswered questions out of the idle timer.
- Use `steer NAME "correction"` during work or `follow NAME "next step"` to
  queue a step. Cancel active work with `cancel NAME SESSION_ID`. Inspect
  `show` and `history NAME` after interruptions before resubmitting.
- Retained conversations expire after 300 idle seconds. Set `--idle-seconds`
  on the role or binding to change that. A later run starts an empty
  conversation with the same role and files. Compare session IDs when
  continuity matters.

Check the effective settings, tool outcomes, changed files, result and router
request IDs. Review changes in the returned workspace, compare the original
commit with the target, integrate deliberately and run the relevant tests.
The worker never applies its output to the checkout. Treat its report as a
claim requiring verification.

## Configure once

Native mode needs Linux, Python 3.11+, Git, Bubblewrap at `/usr/bin/bwrap`,
standalone Pi with the RPC and extension hooks (tested with 1.10.0), and an
existing trusted Anvil provider. Use `pi-workers configure` after the operator
has approved this local runtime. This pins the resolved Pi path, Pi catalog
(`~/.pi/agent/models.json`), HTTPS or loopback router URL and private key file
reference (`!/bin/cat PATH`). No key bytes are copied into the registry.
Only the selected provider and model enter the child. The sandbox shares
network access for inference. Pi's offline flag disables background discovery.

Use `--pi PATH`, `--models-file FILE` and repeated `--allow-model anvil/ALIAS`
during setup for other approved runtime settings. The default is
`anvil/llm.primary`. A conflicting setup is refused. The owner-only registry
under `~/.local/state/codex-pi-coordination/workers` persists outside plugin
versions. Use `--root DIR` before every subcommand for a separate registry.
Keep this directory private. It holds staged files, outputs, last results
and session metadata. To retire a registry, finish active work and confirm no
live workers with `list --all`, then archive any needed outputs before removal.
