# 流量分散关键词

> ⚠️ **v1→v2 迁移提示（2026-11-28）**：本文基于 MCP v1 编写，v1 已于 2026-12-08 下线。
> 调用时请将文中的 v1 工具名按 [`reference/v1-to-v2-mapping.md`](../reference/v1-to-v2-mapping.md) 换成 v2 等效工具，
> 参数一律扁平传递（v1 的 `request` 嵌套已取消），工具清单以 [`reference/tools_index.md`](../reference/tools_index.md) 为准。


找搜索量大但点击集中度低的关键词（蓝海词）。

## 工具
`mcp__sellersprite__keyword_miner` — `{"request": {...}}`

## 筛选参数
- `minSearch`: 5000
- 客户端过滤 `monopolyClickRate < 0.5`（集中度<50%）

## 输出
蓝海关键词表 + 搜索量/购买率/竞价/供需比

## 注意
`monopolyClickRate` 为 0~1，过滤比较 < 0.5
