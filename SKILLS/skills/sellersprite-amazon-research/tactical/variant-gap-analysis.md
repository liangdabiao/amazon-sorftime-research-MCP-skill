# 变体拆解模型

> ⚠️ **v1→v2 迁移提示（2026-11-28）**：本文基于 MCP v1 编写，v1 已于 2026-12-08 下线。
> 调用时请将文中的 v1 工具名按 [`reference/v1-to-v2-mapping.md`](../reference/v1-to-v2-mapping.md) 换成 v2 等效工具，
> 参数一律扁平传递（v1 的 `request` 嵌套已取消），工具清单以 [`reference/tools_index.md`](../reference/tools_index.md) 为准。


分析竞品变体覆盖，找未被覆盖的变体缺口。

## 工具
`mcp__sellersprite__asin_detail` — 扁平参数 `{"marketplace":"US", "asin":"B0XXX"}`

## 步骤
1. 获取 ASIN 变体信息（颜色/尺寸/款式）
2. 分析竞品变体覆盖矩阵
3. 标记缺口

## 输出
变体覆盖矩阵 + 缺口分析 + 建议补充的变体
