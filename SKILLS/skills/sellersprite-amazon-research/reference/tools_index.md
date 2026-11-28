# SellerSprite MCP v2 工具清单（31 个）

> 2026-11-28 基于 v2 endpoint（`https://mcp.sellersprite.com/v2/mcp`）实测提取。
> 全部为**扁平参数** + 严格 JSON Schema（`additionalProperties: false`，多余参数直接报错）。
> 每次调用返回负载顶层带 `billing: {chargedUnits, remainingUnits?}`，须向用户转述扣费。
> v1→v2 对应关系见 `v1-to-v2-mapping.md`。

## ASIN 分析（11）

| 工具名 | 用途 | 必填参数 |
|--------|------|---------|
| `asin_detail` | 1~20 个 ASIN 批量详情（标题/品牌/价格/评分/销量/BSR/变体） | `marketplace`, `asins`（数组） |
| `asin_sales_trend` | 月度销量趋势（父体/子体双口径） | `marketplace`, `asin`, `metrics` |
| `asin_related_list` | 站内关联流量（组合购买/看了又看/相似对比/关联广告，近30天快照） | `marketplace`, `asin` |
| `keepa_trend` | Keepa 历史趋势（共享时间轴扁平结构：顶层 ts 数组） | `marketplace`, `asin` |
| `asin_coreKeyword_trend` | ASIN 核心流量词（TopN 默认 5）月度搜索量趋势 | `marketplace`, `asin` |
| `asin_prediction_sales` | 近 N 天逐日销量与 BSR 估算 | `marketplace`, `asin` |
| `asin_content_list` | 五点描述 + 商品主图 | `marketplace`, `asin` |
| `bsr_prediction_sales` | 按类目节点+大类 BSR 推算日销/月销 | `marketplace`, `categoryId`, `bsr` |
| `ads_insights_lookup` 🆕 | SP 广告洞察（活动/广告组/历史热度） | `marketplace`, `asin` |

## 评论（2）

| 工具名 | 用途 | 必填参数 |
|--------|------|---------|
| `asin_review_list` | 标准版评论（默认≤100 条；星级/媒体/VP/Vine 过滤；**自动归一到父体**；返回 `reviews` 键 + `collectionStatus` + 采集覆盖窗口） | `marketplace`, `asin` |
| `asin_review_list_extended` | 扩展版（≤500 条，可能耗时约 2 分钟，仅在明确要求时用） | `marketplace`, `asin` |

## 商品与类目（10）

| 工具名 | 用途 | 必填参数 |
|--------|------|---------|
| `asin_list` | 商品列表（59 个筛选参数：销量/评分/上架/价格/BSR/卖家类型/尺寸/FBA 费/lqs 等） | `marketplace`（keyword/asins/categoryId 等锚点至少一个） |
| `category_search` | 类目树/节点/命中类目查询（**必须用叶子节点**） | `marketplace` |
| `category_trend` | 类目市场分布/分桶统计（销售/上架/评分/价格/卖家/A+ 视频等） | `marketplace`, `categoryId`, `metrics` |
| `category_top_list` | TopN 集中度排名（头部商品/品牌/卖家，`dimension` 选择） | `marketplace`, `categoryId`, `dimension` |
| `category_ai_feature_list` | 类目 AI 属性挖掘（固定近30天） | `marketplace`, `categoryId` |
| `category_stats_list` | 按市场规模/结构指标筛选类目统计行（49 个参数） | `marketplace`, `categoryId` |
| `category_report_detail` | 类目报告明细（近30天基础盘 / 近24个月汇总+逐月） | `marketplace`, `categoryId` |
| `category_demand_report` | 类目需求趋势（选品指南针口径：商品数/搜索点击/退货率等） | `marketplace`, `categoryId` |
| `category_demand_trend` | 类目 24 个月需求趋势（关键词分页 ≤2000 + Top10 逐月历史） | `marketplace`, `categoryId` |

## 关键词（8）

| 工具名 | 用途 | 必填参数 |
|--------|------|---------|
| `keyword_trend` | 单词基础趋势（搜索量/购买量/购买率/同比环比；36 月时序 `series:[{date,value}]`，**收录前月份为 null**） | `marketplace`, `keyword`, `metrics`（≤6 个） |
| `keyword_batch_info` | 批量关键词当月快照（≤20 词；不存在的词不返回） | `marketplace`, `keywords`（数组） |
| `keyword_related_list` | 词找词扩展（搜量/购买率/竞争度/PPC/SPR/titleDensity 等 32 参数） | `marketplace`, `seedKeyword` |
| `keyword_asin_list` | 品找词：1~10 个 ASIN 的流量关键词 + 命中明细 + 分析状态 | `marketplace`, `asins`（数组） |
| `keyword_conversion_analysis` | PPC 点击/转化/ACOS/CPA/竞价（timeType=WEEK/90D） | `marketplace`, `keyword`, `timeType` |
| `keyword_aba_list` | ABA 正向（keyword 锚点）/反向（asins ≤20）；含 **monopolyClickRate**（Top3 点击占比） | `keyword` 或 `asins`（二选一，不可混用） |
| `keyword_aba_trend` | ABA 排名/搜量/Top3 点击与转化占比历史（周/月；仅覆盖头部排名词） | `marketplace`, `keyword` |
| `keyword_google_trend` | Google Trends 序列（Web/Shopping） | `marketplace`, `keyword` |

## 外部能力（3，目录查询不计费）

| 工具名 | 用途 | 必填参数 |
|--------|------|---------|
| `external_search` | 检索可用外部数据能力目录（Amazon 实时/社媒等） | 无 |
| `external_detail` | 某外部能力的完整入参/出参结构 | `id` |
| `external.call` | 调用外部能力 | `id`, `arguments` |

---

## v2 调用要点

1. **先握手**：initialize → 响应头 `Mcp-Session-Id` → notifications/initialized → 之后全部带该 header
2. **参数严格**：schema 外的参数直接报 `<tool> 不支持参数: xxx`；用 `mcp_call.py --list-tools` 现拉 schema
3. **解析**：优先 `result.structuredContent`；`result.isError=true` 时读负载内 `error.message`（此时 chargedUnits=0 未扣费）
4. **计费**：负载顶层 `billing.chargedUnits/remainingUnits`，每次回复用户必须转述
5. **分页**：`page: {cursor(≤2000), size(≤100)}`；`hasMore`/`nextCursor` 判断续页
6. **时间窗口**：不要根据当前日期主动推断未来周期；`keyword_trend.dateRange` 只在用户明确要求历史窗口时传
