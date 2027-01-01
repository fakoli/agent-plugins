---
id: ant-design:grid-breakpoints
system: ant-design
topic: grid-breakpoints-and-responsive
spec_version: "Ant Design Grid Component (up to v6.3.0)"
source_url: https://ant.design/components/grid
retrieved_at: 2026-12-31
status: active
---

# Ant Design — 7 Grid Breakpoints & `useBreakpoint`

Follows **Bootstrap 4 media query rules** (excluding the "occasionally part"). Breakpoint thresholds can be customized via `ConfigProvider` theme tokens (since **`5.1.0`**).

## 1. Seven Preset Breakpoints

| Breakpoint | Condition | Theme Token (`5.1.0+`) | Notes |
|---|---|---|---|
| `xs` | `screen < 576px` | `screenXS` | Default setting; in `useBreakpoint()`, only takes effect when screen matches min width |
| `sm` | `screen >= 576px` | `screenSM` | — |
| `md` | `screen >= 768px` | `screenMD` | — |
| `lg` | `screen >= 992px` | `screenLG` | — |
| `xl` | `screen >= 1200px` | `screenXL` | — |
| `xxl` | `screen >= 1600px` | `screenXXL` | — |
| `xxxl` | `screen >= 1920px` | `screenXXXL` | **Added in `6.3.0`** |

## 2. Responsive Prop Syntax & `flex` Requirement
- Every `Col` breakpoint prop (`xs`–`xxxl`) accepts `number | object`:
  - **Number shorthand:** `xs={6}` ≡ `xs={{ span: 6 }}`.
  - **Object form:** overrides `{ span, offset, push, pull, order, flex }`.
- **Responsive `flex` (`5.14.0+`):** Requires browser support for **CSS Variables**.
- **`Row` responsive objects:** `gutter` accepts `{ xs: 8, sm: 16, md: 24, lg: 32 }` or mixed `[16, { xs: 8, md: 24 }]`; `align` and `justify` accept breakpoint objects (`4.24.0+`).

## 3. `Grid.useBreakpoint()` Hook
- Access via `const { useBreakpoint } = Grid; const screens = useBreakpoint();`.
- Returns a map of active breakpoint booleans for personalized conditional layouts.
- **Caveat:** `xs` only takes effect when the screen matches the min width.

## Example (TSX)
```tsx
import { Col, Grid, Row } from 'antd';
const { useBreakpoint } = Grid;

export function ResponsiveBoard() {
  const screens = useBreakpoint();
  return (
    <Row gutter={[16, { xs: 8, sm: 16, md: 24, lg: 32 }]} justify={{ xs: 'start', lg: 'space-between' }}>
      <Col xs={24} md={{ span: 16, order: 1 }} xl={18} xxxl={20}>Main ({screens.xxl ? 'wide' : 'std'})</Col>
      <Col xs={24} md={{ span: 8, order: 2 }} xl={6} xxxl={4}>Aside</Col>
    </Row>
  );
}
```
