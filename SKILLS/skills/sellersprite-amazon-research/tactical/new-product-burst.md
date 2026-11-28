# 新品快速爆发

> ⚠️ **v1→v2 迁移提示（2026-11-28）**：本文基于 MCP v1 编写，v1 已于 2026-12-08 下线。
> 调用时请将文中的 v1 工具名按 [`reference/v1-to-v2-mapping.md`](../reference/v1-to-v2-mapping.md) 换成 v2 等效工具，
> 参数一律扁平传递（v1 的 `request` 嵌套已取消），工具清单以 [`reference/tools_index.md`](../reference/tools_index.md) 为准。


找上架不久但销量已快速攀升的新品。

## 工具
`mcp__sellersprite__product_research` — `{"request": {...}}`

## 筛选参数
- `minUnits`: 300, `maxRatings`: 100, `minUnitsCr`: 正增长
- 按 `units` 降序

## 逻辑
上架≤2月 + 月销量≥300 + Review≤100 → 已验证市场需求，评论门槛低。

## 输出
新品 ASIN 列表 + 销量/价格/评分/BSR 对比 + 进入可行性分析

## 注意
响应字段用 `units`(销量)、`revenue`(销售额)、`ratings`(评分)
