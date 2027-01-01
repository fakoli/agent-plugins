---
ids:
  - ant-design:adaptation-left-right
  - ant-design:adaptation-top-bottom
system: ant-design
topic: adaptation-archetypes
spec_version: "Ant Design Layout Spec"
source_url: https://ant.design/docs/spec/layout
retrieved_at: 2026-12-31
status: active
---

# Ant Design — Adaptation Archetypes (Left-Right & Top-Bottom)

Before building any enterprise page, declare which regions remain **fixed** and which scale **dynamically** across `1920`, `1440`, `1366`, and `1280 px`.

## 1. Left-Right Layout
- **Fixed:** Left navigation bar using a common-scale width (`208 px`, `272 px`, or `64 px` collapsed icon rail).
- **Dynamic:** Right main workspace expands and contracts fluidly to fill remaining viewport width.
- **Best for:** Admin consoles, SaaS workbenches, cloud dashboards, deep navigation trees.
- **Trap:** Never size sidebars by percentage (causes menu labels to sprawl on `1920 px` monitors).

## 2. Top-Bottom Layout
- **Fixed floor:** Minimum blank margin areas on both left and right edges.
- **Dynamic:** Once side margins reach their minimum limit on narrower viewports, lock the margin floor and dynamically scale the intermediate main content area (centered at `1152`, `1168`, or `1200 px` on wide boards).
- **Best for:** Documentation portals, overview dashboards, top-nav apps, centered forms.

## Example (Ant Design TSX + CSS)
```tsx
import { Layout } from 'antd';
const { Header, Sider, Content } = Layout;

export function ConsoleShell({ children }: { children: React.ReactNode }) {
  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider width={208} collapsedWidth={64} collapsible>{/* Nav */}</Sider>
      <Layout>
        <Header style={{ height: 64, paddingInline: 24 }}>{/* Top Bar */}</Header>
        <Content style={{ padding: 24, minWidth: 0 }}>{children}</Content>
      </Layout>
    </Layout>
  );
}
```
