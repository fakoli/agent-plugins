---
name: layout-eval
description: Evaluate and score UI layout code, specifications, or competing design variants against Apple HIG, Material Design 3, Microsoft Fluent 2, IBM Carbon, or Ant Design using a dual-assessment rubric and deterministic offline scanner.
---

# Layout Evaluator

Give the user the best version of a layout by combining unanchored holistic judgment with deterministic, token-backed static checks. Never rely solely on vibes or solely on regex lint; synthesize both into a single `/100` score with concrete, doc-linked fixes.

Resolve `<plugin-root>` as `../..` from this skill folder.

## Dual-Assessment Workflow

1. **Assessment A — Unanchored Holistic Review (before running the script):**
   Inspect the layout target as a user would encounter it:
   - Visual hierarchy and grouping (proximity vs. unnecessary box borders)
   - Flow across narrowest, standard, and widest viewports (plus orientation/multitasking)
   - Text expansion, localization, and RTL mirror correctness
   - Ergonomics (touch/gaze targets, safe areas, focus order, visual-to-DOM alignment)
   - System fit (does the screen feel native to the declared design system?)

2. **Assessment B — Deterministic Offline Scan:**
   Run `scripts/layout_eval.py` against one target or multiple competing variants:
   ```bash
   python3 "<plugin-root>/scripts/layout_eval.py" scan --system <sys> <paths...> --json
   python3 "<plugin-root>/scripts/layout_eval.py" compare-variants --system <sys> <variantA> <variantB> --json
   python3 "<plugin-root>/scripts/layout_eval.py" rubric --system <sys>
   ```
   Supported `--system` values: `apple-hig`, `material-3`, `fluent-2`, `carbon`, `ant-design`.

3. **Synthesis Report (`/100`):**
   Read [references/evaluation-rubric.md](references/evaluation-rubric.md) when scoring or arbitrating borderline issues.
   - Start each of the **5 dimensions** at `20` points (`100` total).
   - Deduct per finding by severity (`P0`: `-10`, `P1`: `-5`, `P2`: `-2`, `P3`: `-1`), clamped to `[0, 20]` per dimension.
   - Report the band (`90–100` Exemplary, `75–89` Solid, `60–74` Needs Revision, `<60` Off-Spec), top findings sorted `P0`→`P3`, and link each fix to the exact offline doc via `layout_ref.py doc <remediation_doc>`.
   - Note what static analysis cannot prove (live rendering, screenshots, real screen-reader order, runtime animations).

4. **Variant Selection Protocol:**
   When comparing two or more candidate designs, run `compare-variants` first, then review the top two candidates holistically for hierarchy, content density, and resilience under extreme viewports. Pick the highest-scoring variant with zero unresolved `P0` issues; document any traded-off `P2`/`P3` items.

*Shell unavailable fallback:* Read `skills/layout-eval/references/evaluation-rubric.md` and the target system's `data/tokens.json` via `read_file`, then apply the same 5×20 scoring and severity deductions manually.
