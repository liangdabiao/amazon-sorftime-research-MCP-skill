# 热销低评分产品

> ⚠️ **v1→v2 迁移提示（2026-11-28）**：本文基于 MCP v1 编写，v1 已于 2026-12-08 下线。
> 调用时请将文中的 v1 工具名按 [`reference/v1-to-v2-mapping.md`](../reference/v1-to-v2-mapping.md) 换成 v2 等效工具，
> 参数一律扁平传递（v1 的 `request` 嵌套已取消），工具清单以 [`reference/tools_index.md`](../reference/tools_index.md) 为准。


找月销高但评分低的产品（产品缺陷机会）。

## 工具
`mcp__sellersprite__product_research` — `{"request": {...}}`

## 筛选
- `minUnits`: 1000, `maxRating`: 4.2

## 逻辑
月销高→需求大，评分低→产品有缺陷→改进可抢占市场。

## 输出
候选 ASIN + 评论分析 + 痛点总结 + 改进方向
