---
id: material-3:canonical-list-detail
system: material-3
topic: canonical-list-detail
spec_version: "Material Design 3 Layout (2026)"
source_url: https://m3.material.io/foundations/layout/canonical-examples/list-detail
retrieved_at: 2026-12-31
status: active
---

# Material Design 3 — Canonical List-Detail Layout

Use **list-detail** for **parent-child pairings**: email inbox + message, chat list + conversation, file browser + folder/preview, artist + album detail, settings categories + controls.

## 1. Visible Panes Across Breakpoints

| Breakpoint (`dp`) | Visible Panes | Notes |
|---|---|---|
| Compact (`0–599`) | `1` pane | Either list OR detail visible at a time |
| Medium (`600–839`) | `1` (recommended) or `2` | Use 1 for dense/deep focus; 2 for quick collection switching (pair with bottom nav bar or modal rail to maximize width) |
| Expanded (`840–1199`) | `2` panes | List + detail side by side |
| Large (`1200–1599`) | `2` panes | List + detail side by side |
| Extra-large (`1600+`) | `2` panes | List + detail side by side |

## 2. Chrome Parity Rules (Critical)
- **Back button:** Show in detail header **ONLY in 1-pane** layouts.
- **Selected state:** Highlight active item in list **ONLY in 2-pane** layouts.
- **Visual focus:** Apply explicit/implicit grouping to separate list and detail in 2-pane layouts.

## 3. State-Preserving Transitions (Rotate / Fold / Resize)
- **No selected item:** 1-pane shows list view; 2-pane shows list + **empty-state placeholder** in detail pane.
- **Selected item (1 → 2 panes):** Reveal both panes with selected item highlighted and displayed.
- **Selected item (2 → 1 pane):** Usually show **detail pane + app bar**; in **multi-select** (no deep navigation), keep list visible — or retain the **most recently used pane**. Stay consistent when toggling back.
- **Persistent state:** Retain **scroll position** and read/unread state when switching items.

## Example (React/TSX)
```tsx
export function ListDetail({ isTwoPane, selectedId, onBack, onSelect }: Props) {
  const showList = isTwoPane || !selectedId;
  const showDetail = isTwoPane || Boolean(selectedId);
  return (
    <div className={isTwoPane ? 'grid grid-cols-[360px_1fr] gap-6' : 'grid grid-cols-1'}>
      {showList && <ItemList activeId={isTwoPane ? selectedId : null} onSelect={onSelect} />}
      {showDetail && (
        <DetailPane itemId={selectedId} showBackButton={!isTwoPane} onBack={onBack}
                    emptyPlaceholder="Select an item to view details" />
      )}
    </div>
  );
}
```
