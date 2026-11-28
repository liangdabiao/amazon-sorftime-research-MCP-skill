# 低质量 Listing 高销量

> ⚠️ **v1→v2 迁移提示（2026-11-28）**：本文基于 MCP v1 编写，v1 已于 2026-12-08 下线。
> 调用时请将文中的 v1 工具名按 [`reference/v1-to-v2-mapping.md`](../reference/v1-to-v2-mapping.md) 换成 v2 等效工具，
> 参数一律扁平传递（v1 的 `request` 嵌套已取消），工具清单以 [`reference/tools_index.md`](../reference/tools_index.md) 为准。


找 Listing 质量差但销量高的商品（优化即可超越）。

## 工具
`mcp__sellersprite__product_research` — `{"request": {...}}`

## 筛选
- `minLqs`: 60（质量分≤60）, `minUnits`: 400

## 输出
候选 ASIN + LQS 各维度分 + 优化建议
