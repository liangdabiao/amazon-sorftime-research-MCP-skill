# 季节前置爆破

> ⚠️ **v1→v2 迁移提示（2026-11-28）**：本文基于 MCP v1 编写，v1 已于 2026-12-08 下线。
> 调用时请将文中的 v1 工具名按 [`reference/v1-to-v2-mapping.md`](../reference/v1-to-v2-mapping.md) 换成 v2 等效工具，
> 参数一律扁平传递（v1 的 `request` 嵌套已取消），工具清单以 [`reference/tools_index.md`](../reference/tools_index.md) 为准。


找去年同期搜索量暴增的关键词，提前布局。

## 工具
`mcp__sellersprite__keyword_miner` — `{"request": {...}}`
`mcp__sellersprite__keyword_research_trends` — 扁平参数

## 筛选
- 去年同比环比增长 > 100%
- 当前搜索量处于低点

## 注意
`keyword_research_trends` 字段：`time`/`search`/`chainGrowth`/`yearlyGrowth`

## 输出
季节性关键词表 + 增长曲线 + 建议布局时间
