# Anvil Delivery

Use these skills with an existing Anvil State installation. The host runs the
agents. Anvil State tracks the work across sessions.

| Skill | When to use it |
| --- | --- |
| `$anvil-continuous-delivery` | Start with a PRD, resolve decisions, plan tasks and deliver reviewed changes. |
| `$anvil-swarm` | Start with existing tasks. Coordinate workers and independent reviewers across one or more approved PRDs. |

## Run a swarm

In your project, replace the example PRD IDs with your own. In Claude Code,
invoke the plugin skill as `/anvil-delivery:anvil-swarm`.

**Preview assignments without taking work**

```text
Use $anvil-swarm to preview the next assignments for PRDs api and cli.
Show dependencies and file conflicts. Make no changes.
```

**Execute through review**

```text
Use $anvil-swarm to execute ready tasks for PRDs api and cli.
Keep up to three workers active when safe. Hand off verified changes for review.
```

The coordinator refreshes the board as workers finish. For example, while
one worker builds the API, another can review a completed CLI change. A task
that needs the API waits until its prerequisite is satisfied and available
in its worktree. Other eligible tasks keep moving.

The coordinator shares available agent slots between workers and reviewers.
During edits, it requests focused feedback and checks each fix. Once
`anvil-review` approves a frozen commit, three independent reviewers examine
the whole change while any remaining CI runs. On smaller hosts they queue.
A changed head needs fresh proof, all four approvals and required CI.
Missing capabilities and approval gates appear as blockers on the board.

For a scheduling pilot, compare three comparable groups at fixed model,
effort and review depth. Use the [measurement guide](skills/anvil-swarm/references/measurement.md)
to compare queue time, review cost, throughput and late findings. Preview
stays read-only.

**Extend execution through authorized delivery**

If you want PR delivery, specify the actions you authorize for the selected
PRDs. For example, you can append the following to the execution prompt.

```text
For these PRDs I authorize branch pushes, PR creation, review comments,
intermediate task approvals and serialized merges after all gates pass.
Keep final project validation with me.
```

## Planned migration to Anvil-RS

The Anvil Delivery plugin is the temporary home of `anvil-swarm`. We plan to
move swarm coordination into **Anvil-RS**, the Rust implementation of Anvil.
Until then, this skill uses the current Anvil State interfaces. At migration,
preserve the invocation and existing claim, evidence and approval rules.
