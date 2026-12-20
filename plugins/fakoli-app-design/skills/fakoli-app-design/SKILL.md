---
name: fakoli-app-design
description: Design or review application screens, dashboards, libraries, and data-heavy tools. Use for action hierarchy, buttons, navigation, responsive orientation, icons, charts, interaction states, accessibility, and offline UI behavior.
---

# Fakoli App Design

Start with the action someone came to perform and the evidence that it
succeeded. Inspect the existing screen, data shape, routes, reusable components
and theme before choosing a layout. Preserve working conventions and the user's
chosen stack. For a review, show the observed problem and a concrete correction.
For implementation, build and exercise the requested flow.

## Shape the screen around the task

- For finding an item, put search and filters above the results. Use a table
  for comparing attributes, a list for scanning titles, and a grid when the
  image changes the decision. Show units in headers and align numbers by value.
- For reading and comparing, keep the selection visible beside its details on
  wide screens. On narrow screens use a detail view with a clear return path.
  Preserve query, filters, scroll position and focus on return. Switch when the
  content no longer fits, including long titles and translated labels.
- For monitoring, lead with what changed, when it was checked and what needs
  attention. Keep navigation stable while data refreshes. Distinguish an old
  result from a successful check with no changes.
- Use a horizontal toolbar while labels fit. Wrap related controls together
  or stack in reading order when they collide. Keep the primary action visible
  in portrait and landscape. Collapse secondary actions into a labeled menu.

## Specify the controls

| Intent | Treatment | Check |
| --- | --- | --- |
| Finish the task | One prominent verb and object per decision area | Disable repeat submission while pending and show the outcome nearby |
| Navigate or download | A link with a meaningful destination | Identify file type and size when useful |
| Toggle a view | A labeled switch or pressed button | Expose the current state to assistive technology |
| Run a frequent shortcut | Familiar icon with a name and visible focus | Give icon-only controls an accessible name and a keyboard-accessible hint |
| Delete or overwrite | Separate from the common path | Name the affected item and offer undo or confirmation when loss is irreversible |

Reuse existing spacing, type, radius, color and focus tokens. If starting
fresh, try a 4 px spacing scale with 8 px between related controls and
16–24 px between groups. Use a consistent icon family and optical size.
Prefer generous touch targets near 44 CSS px. Use text or shape alongside
status colors. Check normal text contrast of at least 4.5:1 and essential
control boundaries of at least 3:1 in each supported theme.

Use bars for magnitude, lines for time and a number for a single value.
Include units, date range, missing values and a text or table equivalent.
Prefer a caption over a legend when a single sentence explains the result.
Provide a useful text alternative for meaningful graphics. Hide decorative
icons from screen readers. Respect reduced motion.

## Exercise the flow

1. Test first use, loading, populated results, no matches, failure with retry,
   missing permissions and stale offline data where relevant. Preserve entered
   values after a failed operation. Announce asynchronous results.
2. Check narrow portrait, short landscape, desktop and 200% zoom. Keep the
   page readable down to 320 CSS px. Confine necessary two-dimensional scrolling
   to the table or graphic. Check sticky controls do not hide the focused item.
3. Complete the task with a keyboard. Check focus order, visible focus, Escape
   and focus restoration for dialogs. Test touch without relying on hover.
4. For offline apps, bundle permitted fonts, icons, charts and data locally.
   Test a cold load with a fresh browser profile, empty cache and external
   network access blocked. Follow a real record to its local file. Keep
   unavailable online actions distinct from missing local content.

For a library, try finding a title, opening its source, returning to the same
row, then filtering to zero results and clearing the filter. Report tested
viewports and outcomes, with screenshots when useful. Identify untested states.

## Reference shelf

When an offline collection is available, open its App design reader and search
by topic. Treat downloaded examples as reference material. Check versions and
licenses before reuse. For online examples see [Carbon buttons](https://carbondesignsystem.com/components/button/usage/),
[shadcn layouts](https://ui.shadcn.com/blocks), [Lucide icons](https://lucide.dev/icons/),
[TrueNAS component stories](https://github.com/iXsystems/truenas-ui-components/tree/main/projects/truenas-ui/src/stories)
and [WCAG 2.2](https://www.w3.org/TR/WCAG22/).
