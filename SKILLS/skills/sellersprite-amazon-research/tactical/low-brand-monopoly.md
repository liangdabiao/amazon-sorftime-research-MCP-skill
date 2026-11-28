# 低品牌垄断类目

> ⚠️ **v1→v2 迁移提示（2026-11-28）**：本文基于 MCP v1 编写，v1 已于 2026-12-08 下线。
> 调用时请将文中的 v1 工具名按 [`reference/v1-to-v2-mapping.md`](../reference/v1-to-v2-mapping.md) 换成 v2 等效工具，
> 参数一律扁平传递（v1 的 `request` 嵌套已取消），工具清单以 [`reference/tools_index.md`](../reference/tools_index.md) 为准。


找品牌集中度低的类目（新品牌友好）。

## 工具
`mcp__sellersprite__market_research` — `{"request": {...}}`

## 筛选
- 客户端过滤 `topBrandCrn <= 0.45`（品牌集中度≤45%）

## 输出
低垄断类目列表 + 市场规模/增长/竞争格局

## 注意
`topBrandCrn` 为 0~1，过滤比较 ≤ 0.45
