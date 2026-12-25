# Pangolinfo MCP API 参考

本文件记录 `pangolinfo-amazon-research` 技能用到的 Pangolinfo MCP 工具。工具目录、参数与计费以实时 `tools/list` 和 `pangolinfo_capabilities` 返回为准；如与本文件不一致，以实时 schema 为准。

## 连接方式

服务端点（Streamable HTTP）：`https://mcp.pangolinfo.com/mcp`

`.mcp.json` 配置（与官方快速开始一致；仓库内只放占位符，真实 key 由使用者自行配置，切勿提交真实 key）：

```json
{
  "mcpServers": {
    "pangolinfo": {
      "type": "streamableHttp",
      "url": "https://mcp.pangolinfo.com/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_API_KEY"
      },
      "name": "Pangolinfo MCP",
      "description": "Pangolinfo 亚马逊实时数据服务，需填你自己的 API Key：https://www.pangolinfo.com/"
    }
  }
}
```

不支持自定义 header 的 URL-only 客户端可用查询参数形式：`https://mcp.pangolinfo.com/mcp?api_key=<YOUR_API_KEY>`（特殊字符需 URL 编码）。优先用 header 形式，不要把含真实 key 的 URL 提交进仓库。

获取 API Key：到 [www.pangolinfo.com](https://www.pangolinfo.com/) 注册账号后在控制台获取；产品页为 [Amazon Data MCP](https://www.pangolinfo.com/amazon-data-mcp/)。

连接验证：重连 MCP 后先调用免费的自省工具 `pangolinfo_capabilities`，它会返回当前工具目录、说明与工作流。业务工具均按 points 计费（见下表）。

## 工具清单（技能常用部分）

| 工具 | 用途 | 必填参数 | 计费 | 备注 |
|------|------|----------|------|------|
| `pangolinfo_capabilities` | 自省：列出实时工具目录与工作流 | 无 | 免费 | 首次连接先调用它，再用 `tools/list` 看参数 schema |
| `search_amazon` | 关键词搜索结果页（自然排名、广告位） | `keyword`；`site` 默认 `amz_us`，可选 `platform`（`pc` 默认 / `mobile`） | 1 point/页 | 返回 ASIN、标题、价格、评分、排名、广告位等 |
| `get_amazon_product` | 单产品全字段详情（标题、价格、五点、A+、变体、BSR 等） | `asin`、`domain` | 1 point/页 | ASIN 在该站点不存在时返回 `ASIN_UNAVAILABLE`（retriable=no），不要对同一 ASIN+站点自动重试，先核对站点与 ASIN |
| `get_amazon_delivery_time` | 产品详情 + 按地址的配送时效与高退货提示 | `asin`；可选 `site`、`zipcode` | 2 points/次 | 配送结果随地址变化 |
| `get_amazon_reviews` | 分页评论抓取（星级、日期、Verified 标签、图片/视频） | `asin`；`site` 默认 `amz_us`，`pageCount` 默认 1；可选 `filterByKeyword` | 5 points/页 | `site` 取值见下方站点列表；先小页数试探，再按决策需要加页 |
| `list_seller_products` | 卖家店铺商品列表 | 以实时 schema 为准 | 以实时目录为准 | 调用前先查 `pangolinfo_capabilities` / `tools/list` |
| `list_bestsellers` | Best Sellers 榜单 | `url`（榜单 URL） | 1 point/次 | 返回 rank、ASIN、标题、价格、评分 |
| `list_new_releases` | New Releases 榜单 | `url`（榜单 URL） | 1 point/次 | 返回 rank、ASIN、标题、价格、评分 |
| `scrape_url` | 通用兜底抓取：粘贴任意 Amazon 页面 URL 或裸片段（关键词 / nodeId / sellerId / ASIN） | `parserName` + `url` 与 `content` 二选一 | 1 point/次 | 专用工具不适配页面时再用；站点与邮编规则以实时 schema 为准 |
| `search_categories` | 按关键词模糊搜类目（node_id 未知时用） | `keyword`、`domain` | 2 points/次 | 返回类目 ID 与完整层级路径 |
| `get_category_children` | 取类目子树 | 以实时 schema 为准 | 以实时目录为准 | 调用前先查实时 schema |
| `get_category_paths` | 批量取类目面包屑路径 | `categoryIds[]`（每次 ≤100）；`site` 默认 `amz_us` | 2 points/次 | 返回类目 ID → 完整路径映射 |
| `list_category_products` | 类目下商品列表 | `url`（类目 URL） | 1 point/次 | 返回 ASIN、标题、价格、评分 |
| `filter_categories` | 类目深筛（价格/评分/BSR 等商业指标） | `node_id`、`domain` | 5 points/次 | 返回类目级汇总指标，具体字段以实时 schema 为准 |
| `filter_niches` | 关键词/类目利基市场筛选（带竞争分数） | `keyword` / `node_id` 二选一 | 10 points/次 | 成本较高，先确认决策问题再调用 |
| `calculate_amazon_profit` | US/JP 利润测算：FBA 与自发货的费用、利润、利润率对比 | `asin`、`country`（`US`/`JP`）；价格/尺寸/重量等可选覆盖 | 固定 5 points/次（成功时） | 客户端至少预留 210 秒；可选参数省略时用后端产品数据；超时或断线后先查调用/额度记录，不要直接自动重试 |

完整工具目录（还包括 AI 搜索、跨平台电商、Alexa 等工具）以 `pangolinfo_capabilities` 的实时返回为准，本技能只固定上面这组核心工具的用法。

## 评论工具站点取值（`get_amazon_reviews` 的 `site`）

`amz_us` / `amz_de` / `amz_uk` / `amz_jp` / `amz_fr` / `amz_it` / `amz_es` / `amz_br` / `amz_au` / `amz_mx` / `amz_in` / `amz_eg` / `amz_ae` / `amz_ca` / `amz_nl` / `amz_pl` / `amz_be`

示例：`{"asin":"B0CV4XQP29","site":"amz_nl","pageCount":2}`

注意：Pangolinfo 的站点写法与本仓库其他数据源（如 Sorftime 的 `US`/`DE`）不一致，两边不要直接互抄参数；跨数据源对账时先在结论里注明各自的站点写法与来源。

## 调用注意事项

- 先免费调用 `pangolinfo_capabilities` 确认目录与参数，再调用业务工具；不要仅凭本文件猜参数名。
- 业务工具按 points 计费，批量拉取评论页、大类目深筛前先报预期成本，并只取决策需要的最小页数/范围。
- `calculate_amazon_profit` 与 Alexa 类工具耗时长（利润测算至少预留 210 秒）：等待期间不要重复提交；超时或连接中断后，完成与计费状态未知，先查调用/额度记录再决定是否重提。
- `get_amazon_product` 返回 `ASIN_UNAVAILABLE` 属不可重试：核对 ASIN 与站点，该 ASIN 可能存在于其他站点。
- 任何回答都不要回显 API key；仓库内 `.mcp.json` 的 pangolinfo 条目只保留占位符 `YOUR_API_KEY`。
