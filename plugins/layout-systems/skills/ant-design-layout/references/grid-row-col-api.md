---
id: ant-design:grid-row-col-api
system: ant-design
topic: grid-row-col-api
spec_version: "Ant Design Grid Component (up to v6.3.0)"
source_url: https://ant.design/components/grid
retrieved_at: 2026-12-31
status: active
---

# Ant Design — `Row` & `Col` Flex Grid API

Import: `import { Grid, Row, Col } from 'antd'`. Built on **CSS Flexbox**. **Global Config (`ConfigProvider` component-level) = `×` (not supported on any `Row`/`Col` prop).**

## 1. Structural Rules
- **Strict nesting:** Place content directly inside `Col`, and **only `Col` directly inside `Row`**.
- **Overflow wrap:** When `Col` spans in a `Row` sum to `> 24`, the overflowing `Col` **wraps as a whole** onto a new line (when `wrap={true}`).
- **Hide column:** **`span={0}`** compiles to `display: none`.
- **Recommended gutter formula:** **`(16 + 8n) px`** (`n` = natural number; playground presets: `8, 16, 24, 32, 40, 48 px`).

## 2. `Row` Props

| Prop | Type | Default | Since / Notes |
|---|---|---|---|
| `align` | `'top' \| 'middle' \| 'bottom' \| 'stretch'` or breakpoint object | `'stretch'` | Responsive object: `4.24.0` |
| `gutter` | `number \| string \| object \| array` | `0` | `[h, v]` tuple: `3.24.0`; CSS unit strings (`px`, `rem`, `vw`, `vh`): `5.28.0` |
| `justify` | `'start' \| 'end' \| 'center' \| 'space-around' \| 'space-between' \| 'space-evenly'` or breakpoint object | `'start'` | Responsive object: `4.24.0` |
| `wrap` | `boolean` | `true` | `4.8.0` (`false` prevents wrap for fixed+fill rows) |

## 3. `Col` Props

| Prop | Type | Default | Behavior |
|---|---|---|---|
| `span` | `number` | `-` | `1–24` cells (`0` = `display: none`) |
| `offset` | `number` | `0` | Shifts `Col` right by `N` cells from left |
| `push` / `pull` | `number` | `0` | Moves raster right (`push`) / left (`pull`) for sorting |
| `order` | `number` | `0` | Flex visual order |
| `flex` | `string \| number` | `-` | Number `n` → `flex: n n auto`; pure number string `'n'` → `flex: n 1 0`; raw CSS string (`'100px'`, `'auto'`, `'1 1 200px'`, `'0 1 300px'`, `'none'`) applied directly |

## Example (TSX)
```tsx
import { Col, Row } from 'antd';

export function GridApiDemo() {
  return (
    <>
      <Row gutter={[16, 24]} align="middle" justify="space-between">
        <Col span={18} push={6}>Primary Content</Col>
        <Col span={6} pull={18}>Sidebar</Col>
      </Row>
      <Row wrap={false} gutter="1rem">
        <Col flex="100px">Fixed</Col>
        <Col flex="auto">Fill Rest</Col>
      </Row>
    </>
  );
}
```
