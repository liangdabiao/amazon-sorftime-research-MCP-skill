# `competitor_lookup` — 查竞品 / 商品列表查询

> ⚠️ **v1→v2 迁移提示（2026-11-28）**：本文基于 MCP v1 编写，v1 已于 2026-12-08 下线。
> 调用时请将文中的 v1 工具名按 [`reference/v1-to-v2-mapping.md`](../reference/v1-to-v2-mapping.md) 换成 v2 等效工具，
> 参数一律扁平传递（v1 的 `request` 嵌套已取消），工具清单以 [`reference/tools_index.md`](../reference/tools_index.md) 为准。


对应网页：大数据选品 → 查竞品（`POST /v3/api/competing-lookup`）

## 用途
按 ASIN / 关键词 / 品牌 / 卖家 / 类目 查询 Amazon 商品列表。

## 请求参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `marketplace` | string | 站点 |
| `asins` | array | ASIN 数组，最多 40 |
| `keyword` | string | 关键词 |
| `month` | string | yyyyMM |
| `brand` | string | 品牌名 |
| `sellerName` | string | 卖家名 |
| `nodeIdPath/nodeIdPaths` | string/array | 类目节点 |
| `matchType` | int | 1=词组 2=模糊 3=精准 |
| `page/size` | int | 分页 |
| `variation` | string | "Y" 去重 |
| `order.field` / `order.desc` | string/bool | 排序 |

## 响应字段改名

| 网页 API | MCP 字段 |
|----------|----------|
| `totalUnits` | **`units`** |
| `totalAmount` | **`revenue`** |
| `reviews` | **`ratings`** |
| `bsrRank` | **`bsr`** |
| `sellerType` | **`fulfillment`** |

## 陷阱
1. ASIN 须真实存在，否则 `total=0`
2. 响应读 MCP 名（units/revenue/ratings/bsr）
3. 注意：这是列表查询，与单 ASIN 深度分析（asin_detail）不同
