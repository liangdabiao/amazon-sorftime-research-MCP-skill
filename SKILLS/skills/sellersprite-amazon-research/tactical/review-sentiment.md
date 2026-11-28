# 评论语义分析

> ⚠️ **v1→v2 迁移提示（2026-11-28）**：本文基于 MCP v1 编写，v1 已于 2026-12-08 下线。
> 调用时请将文中的 v1 工具名按 [`reference/v1-to-v2-mapping.md`](../reference/v1-to-v2-mapping.md) 换成 v2 等效工具，
> 参数一律扁平传递（v1 的 `request` 嵌套已取消），工具清单以 [`reference/tools_index.md`](../reference/tools_index.md) 为准。


深度分析差评，聚类痛点并生成产品改良指南。

## 工具
`mcp__sellersprite__review` — 扁平参数 `{"marketplace":"US", "asin":"B0XXX"}`

## ⚠️ 限制
- 每次最多 20 条，分析结果需注明"基于样本"
- 实际字段：`content`(评论)、`date`(日期)

## 步骤
1. 调用 `review` 获取评论
2. 过滤 1-3 星差评，NLP 聚类
3. 统计各痛点频次

## 输出
痛点聚类表 + 各痛点频率 + 改进建议优先级
