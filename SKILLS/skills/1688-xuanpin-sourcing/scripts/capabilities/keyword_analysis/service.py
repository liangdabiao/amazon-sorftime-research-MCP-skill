#!/usr/bin/env python3
"""四维度看词服务：流量等级 / 蓝海度 / ABA前三垄断度 / 相关性（相关性留给 Agent 判）"""

from _errors import ServiceError
from _four_dimensions import (
    blue_ocean_verdict,
    extract_growth,
    extract_latest,
    monopoly_verdict,
    series_start_month,
    traffic_level,
)
from capabilities.market_research import service as mr_service


def _find_aba_row(payload: dict, keyword: str) -> dict:
    """在 ABA 返回里定位当前关键词的行（防御性解析）"""
    rows = mr_service._find_list(payload)
    if not rows:
        # ABA 可能把行放在 keywords / list 等字段
        for key in ("keywords", "keywordList", "abaList"):
            value = payload.get(key) if isinstance(payload, dict) else None
            if isinstance(value, list) and value and isinstance(value[0], dict):
                rows = value
                break
    lowered = keyword.lower()
    for row in rows:
        row_kw = str(row.get("keyword") or row.get("searchTerm") or "").lower()
        if row_kw == lowered:
            return row
    return rows[0] if rows else {}


def _extract_top3_share(row: dict):
    """从 ABA 行里取 Top3 点击/垄断占比（0~1 小数）"""
    if not isinstance(row, dict):
        return None
    for key in ("monopolyClickRate", "top3ClickShare", "top3ClickRate", "clickConcentrationTop3"):
        value = row.get(key)
        if isinstance(value, (int, float)):
            # 部分接口返回百分数（如 22.3 表示 22.3%）
            return value / 100.0 if value > 1.5 else value
    return None


def execute(params: dict, client=None) -> dict:
    keyword = (params.get("keyword") or "").strip()
    if not keyword:
        raise ServiceError("keyword 不能为空，请提供核心词")

    marketplace = (params.get("marketplace") or "US").upper()
    mcp = mr_service.make_client(params, client)

    # 1. 流量等级（月搜量）
    trend = mr_service.keyword_trend(mcp, keyword, marketplace)
    series = trend.get("series", {})
    latest_volume = extract_latest(series.get("searchVolume"))
    yearly_growth = extract_growth(series.get("yearlyGrowth"))
    three_month_growth = extract_growth(series.get("threeMonthGrowth"))
    purchase_rate = extract_latest(series.get("purchaseRate"))
    level = traffic_level(latest_volume)

    # 2. 蓝海度（ASIN 数量）
    total_asins = None
    asin_titles = []
    try:
        products_result = mr_service.fetch_products(mcp, keyword, marketplace, 100)
        raw_total = products_result.get("total")
        if isinstance(raw_total, (int, float)):
            total_asins = int(raw_total)
        else:
            # 无显式总数时，用首屏 100 条 + hasMore 推断
            fetched = len(products_result["items"])
            total_asins = fetched if not products_result.get("has_more") else fetched + 500
            total_note = "估算" if products_result.get("has_more") else "首屏样本"
        asin_titles = [
            str(mr_service._first(item, "title", "name", default=""))[:50]
            for item in products_result["items"][:10]
        ]
    except ServiceError:
        total_note = ""
        total_asins = None

    ocean = blue_ocean_verdict(total_asins)

    # 3. ABA 前三垄断度
    aba_share = None
    try:
        aba_payload, _ = mcp.call_tool("keyword_aba_list", {
            "marketplace": marketplace,
            "keyword": keyword,
            "dateType": "MONTH",
        })
        aba_row = _find_aba_row(aba_payload, keyword)
        aba_share = _extract_top3_share(aba_row)
    except ServiceError:
        aba_share = None

    monopoly = monopoly_verdict(aba_share)

    # ── 输出 ──
    lines = [f"## 🧭 四维度看词：{keyword}（{marketplace}）", ""]
    lines.append("| 维度 | 结论 |")
    lines.append("|:-----|:-----|")

    volume_str = f"{int(latest_volume):,}" if latest_volume is not None else "无数据"
    growth_parts = []
    if yearly_growth is not None:
        growth_parts.append(f"同比 {yearly_growth:+.1%}")
    if three_month_growth is not None:
        growth_parts.append(f"近三月 {three_month_growth:+.1%}")
    growth_str = "，".join(growth_parts) if growth_parts else "增长率无数据"
    start_month = series_start_month(series.get("searchVolume"))
    start_str = f"，{start_month} 起量" if start_month else ""
    lines.append(f"| **流量等级** | **{level} 级**（月搜 {volume_str}；{growth_str}{start_str}） |")
    lines.append(f"| **蓝海度** | {ocean} |")
    lines.append(f"| **ABA 前三垄断度** | {monopoly} |")

    if asin_titles:
        lines.append("| **相关性（Agent 判）** | 见下方标题样本，由 Agent 判断商品与词的语义一致性 |")
    else:
        lines.append("| **相关性（Agent 判）** | 标题样本拉取失败，需人工核对 |")
    lines.append("")

    if purchase_rate is not None:
        lines.append(f"> 购买率参考：{purchase_rate:.2%}")

    if asin_titles:
        lines.append("")
        lines.append("### 相关性判断素材（Top 标题样本）")
        for index, title in enumerate(asin_titles, 1):
            lines.append(f"{index}. {title}")
        lines.append("")
        lines.append("> **Agent 动作**：逐条判断标题与核心词语义是否一致，统计一致占比并给出相关性结论。")

    billing_note = mcp.billing_note()
    if billing_note:
        lines.append(f"\n---\n{billing_note}")

    return {
        "success": True,
        "markdown": "\n".join(lines),
        "data": {
            "keyword": keyword,
            "marketplace": marketplace,
            "dimensions": {
                "traffic_level": level,
                "latest_search_volume": latest_volume,
                "yearly_growth": yearly_growth,
                "three_month_growth": three_month_growth,
                "purchase_rate": purchase_rate,
                "asin_count": total_asins,
                "asin_count_note": locals().get("total_note", ""),
                "aba_top3_click_share": aba_share,
            },
            "relevance_samples": asin_titles,
        },
    }
