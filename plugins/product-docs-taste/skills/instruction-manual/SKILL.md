---
name: instruction-manual
description: Write, update, or test a step-by-step instruction manual, setup guide, how-to, or operating procedure. Use when a reader must complete a task from a known starting point, including turning a demonstrated workflow into repeatable instructions with screenshots, checks and recovery steps.
---

# Instruction Manual

Write for the person doing the work. A reader who missed the demonstration should be able to finish, tell whether it worked, and recover from a predictable mistake.

## Reconstruct the task

- Identify the reader, the starting state, the intended result and one observation that proves it. If the task involves several people or devices, mark exactly where responsibility changes hands and what crosses that boundary.
- Use the requested audience and destination. For a public manual, replace private names, addresses, account data and identifiers with consistent examples. Keep operational details in the appropriate private runbook.
- Trace one successful path using current evidence. Check the actual interface, command help, implementation, manufacturer instructions or official documentation as appropriate. Reconcile version differences. Treat past transcripts as clues. Omit false starts unless they teach a useful recovery.
- Separate what ships with the product from local conveniences. For any prerequisite the reader cannot install from the guide, say who provides it, how to check it and where to stop if it is missing. Ask only about consequential gaps.

## Write the procedure

Start with the outcome and prerequisites. For a long task give readers a short route through its stages. If two paths converge, explain the shared steps once and link to the point where they rejoin. For a small task a single numbered list may be enough.

1. **Locate the action.** Name the workspace, machine, role or physical part when ambiguous. Use the exact menu path and button labels. Show where to find the inputs before asking for them.
2. **Do one meaningful thing.** Start with a verb. Put the effects of a costly, destructive or privilege-changing action before the commitment. Separate preview from applying a change. Mark optional branches and their exit conditions.
3. **Show what success looks like.** Give an observable result, example response, indicator or expected state. Explain what a partial success leaves unproven. Tell the reader where the next step uses a returned value.
4. **Give a safe way back.** Pair likely symptoms with the smallest discriminating check and the next safe action. If an action might already have succeeded, inspect its result before suggesting a retry. Explain cleanup and any effects it cannot reverse.

For command-line work, distinguish commands, sample output and configuration. Use short copyable blocks, specify the shell and working directory when relevant and define every substitution. Prefer supported commands. Keep secrets out of examples, process arguments, logs and screenshots.

## Illustrate decisions

Capture the screen where the reader has to choose, especially for similarly named controls. Use a blank form or sample account and crop to the action with enough surrounding context to locate it. Place each image beside the step with meaningful alt text. All required information must be available as text.

Inspect the actual image bytes as rendered, including edges, tabs, account menus, notifications and identifiers. Check for embedded metadata and private links. Exclude unsafe captures from the commit entirely. If access is unavailable, provide precise text, clearly label any illustration and name the missing capture. Never pass a reconstruction off as a screenshot.

## Test from the reader's starting point

- Walk the instructions in order without filling gaps from memory. Try a common wrong choice and check the recovery when safe. For example, a shared calendar can appear connected while its events are visible only to the owner. Verify a sample event from the intended reader's view.
- Use reversible fixtures, offline checks or read-only observations within the authorized scope. Writing instructions alone gives no permission to run live mutations, change permissions or publish. State which steps were tested, inspected or left unverified.
- For a website, integrate navigation and cross-links. Run its build and link checks. Inspect the rendered guide on wide and narrow screens for readable images, usable code blocks, headings and working anchors. If publication is authorized, verify the public page and assets after deployment.
- Before sharing, check the exact outgoing files, generated pages, image metadata, links, commit authors and trailers, and any attachments for personal details. Use the approved public author identity. Keep raw captures and private drafts out of outgoing history.
- Deliver the manual or link first. Summarize any unresolved prerequisites and test limits separately so maintenance notes do not become reader instructions.
