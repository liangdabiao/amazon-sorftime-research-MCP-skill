# 高毛利轻小品

> ⚠️ **v1→v2 迁移提示（2026-11-28）**：本文基于 MCP v1 编写，v1 已于 2026-12-08 下线。
> 调用时请将文中的 v1 工具名按 [`reference/v1-to-v2-mapping.md`](../reference/v1-to-v2-mapping.md) 换成 v2 等效工具，
> 参数一律扁平传递（v1 的 `request` 嵌套已取消），工具清单以 [`reference/tools_index.md`](../reference/tools_index.md) 为准。


找 FBA 运费低、毛利高的轻小商品。

## 工具
`mcp__sellersprite__product_research` — `{"request": {...}}`

## 筛选
- `maxFba`: 4, `minProfit`: 0.5, `fulfillment`: "FBA"

## 输出
候选商品 + 销量/价格/利润/运费 + 进入建议
