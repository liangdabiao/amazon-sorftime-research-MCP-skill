# 隐形爆款

> ⚠️ **v1→v2 迁移提示（2026-11-28）**：本文基于 MCP v1 编写，v1 已于 2026-12-08 下线。
> 调用时请将文中的 v1 工具名按 [`reference/v1-to-v2-mapping.md`](../reference/v1-to-v2-mapping.md) 换成 v2 等效工具，
> 参数一律扁平传递（v1 的 `request` 嵌套已取消），工具清单以 [`reference/tools_index.md`](../reference/tools_index.md) 为准。


找上架不久、销量高但评论极少的产品。

## 工具
`mcp__sellersprite__product_research` — `{"request": {...}}`

## 筛选参数
- `minUnits`: 500, `maxRatings`: 50

## 逻辑
上架≤3月 + 月销≥500 + Review≤50 → 极低评论高销量信号。

## 输出
候选 ASIN 列表 + 流量来源分析 + 风险提示
