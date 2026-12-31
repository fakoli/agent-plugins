---
id: carbon:stacking
system: carbon
topic: stack-component
spec_version: "IBM Carbon Spacing Overview"
source_url: https://www.carbondesignsystem.com/building-blocks/foundations/spacing/overview#stacking
retrieved_at: 2026-12-31
status: active
---

# IBM Carbon — `Stack` Component

`Stack` is Carbon's parent-owned layout utility that applies equal spacing between sibling items along either a **vertical** or **horizontal** axis.

## 1. Core Model
- **Components do NOT own outer margins.** Delegate positioning and sibling rhythm to parent `Stack` containers so leaf components stay reusable in any layout.
- Supports both **horizontal** and **vertical** orientations.
- Pulls spacing directly from the Carbon spacing scale (`$spacing-01`–`$spacing-13`).
- Also supports a **custom `gap` property** for rare justified exceptions.
- Reference: React Storybook (`layout-stack--overview`).

## Model-Failure Traps
- Baking `margin-bottom: 24px` into reusable form inputs, buttons, or cards instead of wrapping them in a parent `<Stack gap={6}>`.

## Example (Carbon React)
```tsx
import { Stack, TextInput, Button } from '@carbon/react';

export function ProfileForm() {
  return (
    <Stack gap={6}>
      <TextInput id="name" labelText="Display name" />
      <TextInput id="role" labelText="Role" />
      <Stack orientation="horizontal" gap={4}>
        <Button kind="secondary">Cancel</Button>
        <Button kind="primary">Save</Button>
      </Stack>
    </Stack>
  );
}
```
