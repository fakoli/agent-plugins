---
system: cross-system
topic: evaluation-rubric
spec_version: Layout Systems Eval Rubric v1
source_url: https://github.com/fakoli/agent-plugins
retrieved_at: 2026-12-31
status: active
---

# Layout Systems Evaluation Rubric (v1)

This rubric scores any UI layout implementation or specification out of **100 points** across five equally weighted dimensions. It pairs unanchored holistic review (Assessment A) with deterministic checks in `scripts/layout_eval.py` (Assessment B).

## 1. Five Dimensions (20 Points Each)

| Dimension Key | Max Pts | What It Measures |
|---|---:|---|
| `token_fidelity` | 20 | Uses real spacing tokens, approved scales, even/grid multiples, and rejects nonexistent tokens (`size440`, `$spacing-00`). |
| `grid_and_structure` | 20 | Honors system column counts (4/8/16 Carbon, 24 Ant Design), container nesting (`Row > Col`), pane caps (`≤3` M3), and `Stack`/`gap`. |
| `adaptability_and_responsiveness` | 20 | Correct breakpoints (no 1px dead zones, no cross-system leakage), fluid/fixed region declarations, and safe handling of wide/narrow viewports. |
| `accessibility_and_ergonomics` | 20 | Touch/gaze target floors (`44×44` iOS/Web, `48×48` M3/Android, `≥16pt` clear gap visionOS), safe areas, overlay density limits. |
| `i18n_and_platform_craft` | 20 | Logical edges (`leading`/`trailing`/inline-start), RTL media exceptions, tvOS overscan insets, and platform-native layout rules. |

## 2. Severity Deductions

Each dimension starts at `20` points and is clamped to `[0, 20]` after deductions:

| Severity | Penalty | Meaning |
|---|---:|---|
| `P0` | `-10` | Spec violation, broken container contract, inaccessible overlay, or nonexistent token. Blocks shipping. |
| `P1` | `-5` | Significant platform, ergonomic, RTL, or breakpoint failure that harms real users. |
| `P2` | `-2` | Off-scale spacing, structural drift, or missing resilience safeguard. |
| `P3` | `-1` | Minor polish, consistency, or maintainability improvement. |

## 3. Rating Bands

| Total Score | Band | Guidance |
|---:|---|---|
| `90–100` | Exemplary | Ready to ship once live viewport and keyboard/screen-reader checks pass. |
| `75–89` | Solid | Fix remaining `P1` items before release; `P2`/`P3` can be batched. |
| `60–74` | Needs Revision | Structural or ergonomic gaps remain; revise before advancing. |
| `<60` | Off-Spec | Fundamental mismatch with the target design system; rework layout grammar. |

## 4. Dual-Assessment Rules

- **Assessment A (Holistic):** Review hierarchy, grouping, negative space, reading order, extreme viewports, and long/RTL strings *before* looking at automated scores so findings stay unanchored.
- **Assessment B (Automated):** Run `scripts/layout_eval.py scan --system <sys> <paths...> --json` to catch exact token, breakpoint, nesting, and target-floor defects deterministically.
- **Synthesis:** Merge both sets without double-counting the same line/defect. Cite the exact `remediation_doc` (`layout_ref.py doc <target>`) for every finding so fixes come from offline specs rather than guesses.
- **Honest Limits:** Static scanning cannot prove visual balance, contrast, live focus traps, animation smoothness, or rendered text clipping. Note unverified runtime checks in the final report.

## 5. Multi-Variant Winner Protocol

When evaluating competing designs (`A`, `B`, `C`):

1. Run `layout_eval.py compare-variants --system <sys> <A> <B> [...] --json` to rank variants deterministically (higher `total_score`, fewer `P0`, fewer `P1`, fewer total findings).
2. Disqualify any variant with unresolved `P0` violations from automatic selection until fixed.
3. Compare the top two variants holistically for visual hierarchy, clarity, and minimal complexity before declaring the winner.
