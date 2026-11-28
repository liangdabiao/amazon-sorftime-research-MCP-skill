# 标题密度漏洞

> ⚠️ **v1→v2 迁移提示（2026-11-28）**：本文基于 MCP v1 编写，v1 已于 2026-12-08 下线。
> 调用时请将文中的 v1 工具名按 [`reference/v1-to-v2-mapping.md`](../reference/v1-to-v2-mapping.md) 换成 v2 等效工具，
> 参数一律扁平传递（v1 的 `request` 嵌套已取消），工具清单以 [`reference/tools_index.md`](../reference/tools_index.md) 为准。


找标题密度低的长尾词（竞品未优化的关键词）。

## 工具
`mcp__sellersprite__keyword_miner` — `{"request": {...}}`

## 筛选
- `minSearch`: 500
- 客户端过滤 `titleDensity <= 5`

## 输出
低标题密度词表 + 搜索量 + 建议埋词位置

## 注意
结合 `keyword_research` 验证需求趋势
