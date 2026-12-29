---
name: review-repeatability
description: Compare repeated code reviews of one pinned change by issue ID, severity and time to verdict. Use for review variability, model comparisons or an offline HTML report from existing results.
---

# Review repeatability

For existing results or the bundled example, skip live reviews. Use Python 3.10 or newer.
Resolve `skill` to the directory containing this SKILL.md and run from the user's
writable project. Choose a new output filename. Never write into the plugin cache.

```sh
python3 "$skill/scripts/report.py" "$skill/assets/example.json" --public report.html
```

The example should report one complete recovery in four fresh attempts.
For real results, substitute a local numeric scorecard for the example path.
The renderer refuses existing files and makes no network or model calls.

## Freeze the comparison

- Use one exact base, head, diff and evidence packet per scorecard. Keep later fixes, labels, prior reviews and model identities out of the reviewer context. Store those privately outside the checkout.
- Give each distinct failure an integer ID. Match the trigger and consequence. Split different failures on the same line, merge duplicates and keep IDs stable if a verdict renumbers them.
- Freeze the nonempty original actionable set as `reference`. Freeze independently documented defects as `documented` before scoring. Reuse IDs for overlaps. An issue absent from that list may still be real. Leave the list empty when unknown.
- If an earlier result defined the reference, flag it as the anchor. Report recovery on fresh trials separately. A single change measures consistency on that change.

## Collect only the requested runs

Confirm the call limit, route and allowed cost before new inference. Keep model, runtime, evidence, effort, tools, sampling, isolation, concurrency and independent judge fixed for repeats. For model comparisons change only the model, pair fresh trials and rotate order (AB, BA). Keep the private alias key. Use fresh conversations, keep failed attempts and stop at the authorized count.

With Anvil Review, inspect `anvil-review harnesses --json` and use a fresh case per run. Pin the model and independent judge explicitly. Preserve configured provider restrictions. Serialize local reviewers when required. Time from submission through final verdict using a monotonic clock. Run `anvil-review validate --case-dir CASE --json`. Check the actual head, model, request, finish reason, retries and fallback. Flag incompatible, duplicate, degraded or unverified trials. Never promote from this diagnostic.

## Score blind

Copy [the numeric template](assets/example.json) into a private work directory. Use at most 1,000,000 bytes and 1–200 runs. Randomize the verdicts before matching, conceal group and duration, and reconcile disputed matches against a test or the diff before revealing the key.

- Each run needs an anonymous A–Z group, elapsed seconds (greater than zero and at most 86,400) and arrays of unique issue IDs (1–99). Use `fix` for independently accepted fixes and blockers, `minor` for nits or cleanup, and `proposed` for issues raised before judgment. Keep `fix` and `minor` disjoint. Omit `proposed` if unavailable. Include extra findings with fresh IDs.
- Use `"anchor": true` once at most, with `fix` matching `reference` exactly. For an incomplete or invalid trial record group, elapsed seconds and `"invalid": true`. Optionally include `reason` from `limit`, `timeout`, `fallback`, `incomplete` or `mismatch`. For a partial verdict, supply both `fix` and `minor` (either may be empty). Otherwise omit both. They appear for context and stay out of valid-only scores. Preserve the full cause privately. Invalid trials prevent a clean comparison.
- Render with the command above using the filled file. The tool computes intersections by ID and reports both fresh and per-run outcomes. Check losses before comparing speed. Record disagreements, load and cache differences privately. To compare models broadly, add independent changes, clean controls and follow-ups. Compare confirmed retention, precision, recall, F1, raw false positives, failures and end-to-end percentiles per workload.
- The export accepts a numeric scorecard, never raw reviews. It includes timings, issue IDs, group letters and outcomes. Check those patterns and the filename for identifying details. Keep the label key and original receipts separate. A public file is local until the owner authorizes sharing.
