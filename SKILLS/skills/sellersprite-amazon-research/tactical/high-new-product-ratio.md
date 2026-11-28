# 高新品占比市场

> ⚠️ **v1→v2 迁移提示（2026-11-28）**：本文基于 MCP v1 编写，v1 已于 2026-12-08 下线。
> 调用时请将文中的 v1 工具名按 [`reference/v1-to-v2-mapping.md`](../reference/v1-to-v2-mapping.md) 换成 v2 等效工具，
> 参数一律扁平传递（v1 的 `request` 嵌套已取消），工具清单以 [`reference/tools_index.md`](../reference/tools_index.md) 为准。


找新品占比高且新品仍能出单的类目。

## 工具
`mcp__sellersprite__market_research` — `{"request": {...}}`
- `newProduct`: 6

## 筛选
- 客户端过滤 `l6NewRatio > 0.05`（新品占比>5%）

## 输出
高新品占比类目 + 市场规模/趋势/竞争

## 注意
`l6NewRatio` 为 0~1，过滤 > 0.05
