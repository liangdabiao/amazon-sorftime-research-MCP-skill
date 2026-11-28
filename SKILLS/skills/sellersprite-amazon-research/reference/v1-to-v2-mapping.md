# v1 → v2 迁移映射（等效调用示例）

> 供 `comprehensive/`、`tactical/`、`reference/` 旧文档迁移使用：旧文档中的 v1 工具名按本表换成 v2 等效调用。
> v1 endpoint（`https://mcp.sellersprite.com/mcp`）已于 2026-12-08 下线，**不要再调**。

## 调用方式变化

| 事项 | v1 | v2 |
|------|----|----|
| Endpoint | `https://mcp.sellersprite.com/mcp` | `https://mcp.sellersprite.com/v2/mcp` |
| 会话 | 直调 tools/call 即可 | **必须握手**（initialize→Mcp-Session-Id→initialized） |
| 参数 | 一部分 `{"request": {...}}` 嵌套 | **全部扁平**，且严格 schema 校验 |
| 站点参数 | `marketplace` | `marketplace`（枚举扩展到 13 站点） |
| 结果解析 | `result.content[0].text` 二次解析 | **优先 `result.structuredContent`** |
| 计费 | 无 | 负载顶层 `billing.{chargedUnits, remainingUnits}`，须转述用户 |
| 判成功 | 负载内 `code: "OK"` | `result.isError = false`（负载结构因工具而异） |

## 工具映射与等效调用示例

### 选品 / 商品

```text
v1: product_research  {"request": {"marketplace":"US", "nodeIdPath":"...", "size":50, ...筛选}}
v2: asin_list         {"marketplace":"US", "categoryId":"...", "sales":{"min":300}, "page":{"cursor":0,"size":50}}

v1: competitor_lookup {"request": {"marketplace":"US", "brandInclude":"Anker", ...}}
v2: asin_list         {"marketplace":"US", "brandInclude":["Anker"], ...}   # brandInclude 为数组

v1: product_node      {"request": {"marketplace":"US", "keyword":"wireless microphone"}}
v2: category_search   {"marketplace":"US", "keyword":"wireless microphone"}  # 仍须用叶子节点 categoryId
```

### 市场全景（v1 的 15 个 market_* 工具 → v2 的 5 个 category_* 工具）

```text
v1: market_research                    → v2: category_report_detail {"marketplace":"US","categoryId":"...","dataRange":...}
v1: market_research_statistics          → v2: category_stats_list（49 个筛选参数）
v1: market_price_distribution           → v2: category_trend {"metrics":["priceDistribution"]}（分桶统计）
v1: market_brand_concentration          → v2: category_top_list {"dimension":"brand"}
v1: market_product_concentration        → v2: category_top_list {"dimension":"product"}
v1: market_seller_concentration         → v2: category_top_list {"dimension":"seller"}
v1: market_rating_distribution 等       → v2: category_trend 对应 metrics
v1: market_listing_date_distribution    → v2: category_trend（上架分桶）
v1: market_seller_country_distribution  → v2: category_trend（卖家所属地）
v1: market_product_demand_trend         → v2: category_demand_report / category_demand_trend
```

### 关键词

```text
v1: keyword_miner            {"request": {"marketplace":"US","keyword":"lavalier microphone wireless","size":100}}
v2: keyword_related_list     {"marketplace":"US","seedKeyword":"lavalier microphone wireless","page":{"size":100}}

v1: keyword_research         （v1 忽略 keyword 参数，返回全局热词）
v2: keyword_asin_list        {"marketplace":"US","asins":["B0XXX"]}      # 品找词，按 ASIN 反查
或  keyword_related_list     {"marketplace":"US","seedKeyword":"..."}    # 词扩展

v1: keyword_research_trends  {"marketplace":"US","keyword":"..."}
v2: keyword_trend            {"marketplace":"US","keyword":"...",
                              "metrics":["searchVolume","purchaseVolume","purchaseRate","yearlyGrowth","threeMonthGrowth"]}
    # 返回 series:[{date,value}]；旧文档的 time/search 字段名已废弃
或  keyword_batch_info       {"marketplace":"US","keywords":["词1","词2"]}   # ≤20 词当月快照

v1: keyword_order            → v2: keyword_conversion_analysis {"marketplace":"US","keyword":"...","timeType":"WEEK"}
```

### 流量

```text
v1: traffic_keyword          {"request": {...}}        → v2: keyword_asin_list {"marketplace":"US","asins":["B0XXX"]}
v1: traffic_keyword_stat     （扁平）                   → v2: keyword_asin_list（返回整组分析状态字段）
v1: traffic_source           （v1 实测数据不可信）       → v2: 无直接替代；用 keyword_asin_list + asin_related_list
v1: traffic_listing/stat     → v2: asin_related_list    {"marketplace":"US","asin":"B0XXX"}   # 关联流量（近30天快照）
v1: traffic_extend           → v2: keyword_related_list（区间筛选参数更丰富）
```

### ABA / 趋势

```text
v1: aba_research_weekly   {"request":{...}}   → v2: keyword_aba_list {"marketplace":"US","keyword":"...","dateType":"WEEK"}
v1: aba_research_monthly  {"request":{...}}   → v2: keyword_aba_list {"marketplace":"US","keyword":"...","dateType":"MONTH","date":"202610"}
v1: aba_research_trend    （旧文档警告只有 searches/rank 字段）
                            → v2: keyword_aba_trend {"marketplace":"US","keyword":"..."}
                              # v2 增强：返回 Top3 点击/转化占比（monopolyClickRate 等），刻度 0~1
v1: google_trend          {"request":{...}}   → v2: keyword_google_trend {"marketplace":"US","keyword":"..."}
```

### ASIN / Keepa / 评论

```text
v1: asin_detail            {"marketplace":"US","asin":"B0XXX"}
v2: asin_detail            {"marketplace":"US","asins":["B0XXX"]}        # 改为数组，可批量 1~20

v1: asin_prediction        → v2: asin_prediction_sales {"marketplace":"US","asin":"B0XXX"}
v1: keepa_info             → v2: keepa_trend {"marketplace":"US","asin":"B0XXX"}
    # v1 取 buyBox/bsr 数组；v2 为共享时间轴扁平结构（顶层 ts 数组），字段口径见工具 schema

v1: review                 {"marketplace":"US","asin":"B0XXX"}   # 最多 20 条，size 无效
v2: asin_review_list       {"marketplace":"US","asin":"B0XXX","limit":100}   # ≤100 条，可 star/hasMedia/vine 过滤
或  asin_review_list_extended  （≤500 条，约 2 分钟，仅在明确要求时用）
    # v2 自动归一到父体；返回 reviews 键 + collectionStatus + coverage 窗口——报告必须注明采集覆盖范围
```

### v2 独有新增（v1 无）

```text
ads_insights_lookup    {"marketplace":"US","asin":"B0XXX"}   # SP 广告洞察
asin_related_list      {"marketplace":"US","asin":"B0XXX"}   # 组合购买/看了又看/相似对比
asin_content_list      {"marketplace":"US","asin":"B0XXX"}   # 五点描述+主图
asin_coreKeyword_trend {"marketplace":"US","asin":"B0XXX"}   # 核心流量词月度趋势
bsr_prediction_sales   {"marketplace":"US","categoryId":"...","bsr":1234}
external_search / external_detail / external.call              # 外部数据能力目录（不计费）
```

### v2 未包含（v1 有，暂不可用）

```text
trademark_list / trademark_detail / trademark_stats / trademark_country_list   # 商标查询，v2 未收录
```
