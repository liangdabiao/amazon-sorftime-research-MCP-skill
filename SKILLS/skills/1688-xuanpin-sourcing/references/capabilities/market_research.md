# Capability: market_research（市场调研）

## 功能

卖家精灵 MCP 三件套：`keyword_trend`（核心词 36 个月趋势）→ `asin_list`（关键词 ASIN 池）→ `asin_review_list`（头部父体评论样本）。

## CLI 调用

```bash
python3 {baseDir}/cli.py market_research --keyword "board game" \
    [--marketplace US] [--asin-limit 50] [--review-asins 3] [--review-limit 50]
```

| 参数 | 默认 | 说明 |
|------|------|------|
| `--keyword` | 必填 | 核心词或产品描述（英文） |
| `--marketplace` | US | 站点代码：US/UK/DE/FR/IT/ES/JP/CA/AU/MX/IN/BR/AE |
| `--asin-limit` | 50 | ASIN 池抓取数（≤100/页；越大越耗配额） |
| `--review-asins` | 3 | 拉评论的头部商品数（按评论数排序取前 N） |
| `--review-limit` | 50 | 每个商品评论条数（≤100） |

**配额提示**：每次工具调用计费（keyword_trend 1 次 + asin_list 1 次 + 每个评论商品 1 次）。
命令末尾「💰 卖家精灵额度」行须原样转述给用户。

## 输出结构

markdown：词趋势表 → 市场概览（价格带/评分/品牌 Top5/上架月份分布）→ 商品池样本表 → 头部评论样本（带星级、Vine 标记、采集状态与覆盖区间）。

data：
- `trend.series`：searchVolume / purchaseVolume / purchaseRate / yearlyGrowth / threeMonthGrowth 的逐月时序
- `market_stats`：价格统计、品牌集中度、上架分布
- `products`：ASIN 池原始数据（asin/title/price/rating/reviewCount/parentAsin 等防御性字段）
- `reviews`：按父体 ASIN 分组的评论

## Agent 加工要求

- 评论样本只给方向不做统计结论（样本小、Vine 占比高时更须注明）
- 差评主题应转化为产品需求（如「比想象中小」→ 做大尺寸；「有气味」→ 问工厂气味与安检）
- 蓝海/垄断结论请用 `keyword_analysis`，本命令只给原始盘面
