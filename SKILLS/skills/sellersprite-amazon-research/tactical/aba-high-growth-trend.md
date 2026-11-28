# ABA 高增长趋势词

> ⚠️ **v1→v2 迁移提示（2026-11-28）**：本文基于 MCP v1 编写，v1 已于 2026-12-08 下线。
> 调用时请将文中的 v1 工具名按 [`reference/v1-to-v2-mapping.md`](../reference/v1-to-v2-mapping.md) 换成 v2 等效工具，
> 参数一律扁平传递（v1 的 `request` 嵌套已取消），工具清单以 [`reference/tools_index.md`](../reference/tools_index.md) 为准。


通过 ABA 数据发现近 3 月持续增长的关键词。

## 工具
`mcp__sellersprite__keyword_research` — `{"request": {...}}`
`mcp__sellersprite__keyword_research_trends` — 扁平参数 `{"marketplace":"US", "keyword":"..."}`

## 筛选逻辑
- 近 3 月搜索排名持续上升
- `monopolyClickRate` < 50%（0~1 比较 < 0.5）
- `supplyDemandRatio` 20-80

## 输出
高增长关键词表 + 搜索量趋势 + 竞争度 + PPC 竞价

## 注意
`keyword_research_trends` 字段：`time`/`search`/`chainGrowth`(环比)
