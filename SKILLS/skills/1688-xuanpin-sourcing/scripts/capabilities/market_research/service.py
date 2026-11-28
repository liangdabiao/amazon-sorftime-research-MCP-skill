#!/usr/bin/env python3
"""卖家精灵市场调研服务：核心词趋势 + ASIN 商品池 + 头部评论样本"""

import statistics
from collections import Counter
from typing import Optional

from _errors import ServiceError
from _mcp_client import SellerSpriteMCP
from capabilities.configure import service as configure_service

TREND_METRICS = ["searchVolume", "purchaseVolume", "purchaseRate", "yearlyGrowth", "threeMonthGrowth"]


def make_client(params: dict, existing_client=None) -> SellerSpriteMCP:
    """创建/复用 MCP 客户端（full_pipeline 传入已有 client 以合并计费统计）"""
    if existing_client is not None:
        return existing_client
    key = params.get("secret_key") or configure_service.read_secret()
    if not key:
        raise ServiceError("卖家精灵密钥未配置，请先运行 `cli.py configure YOUR_KEY`")
    return SellerSpriteMCP(key, params.get("endpoint") or configure_service.read_endpoint())


def _find_list(payload: dict) -> list:
    """在工具返回负载中定位列表（商品/评论等，字段名防御性解析）"""
    if not isinstance(payload, dict):
        return []
    for key in ("items", "products", "list", "asins", "records", "reviews", "data"):
        value = payload.get(key)
        if isinstance(value, list) and value and isinstance(value[0], dict):
            return value
    # 嵌套一层 data.xxx
    nested = payload.get("data")
    if isinstance(nested, dict):
        return _find_list(nested)
    return []


def _first(item: dict, *keys, default=None):
    """从字典里按候选键名顺序取第一个非空值"""
    for key in keys:
        value = item.get(key)
        if value is not None and value != "":
            return value
    return default


def _as_number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def keyword_trend(client: SellerSpriteMCP, keyword: str, marketplace: str) -> dict:
    payload, _ = client.call_tool("keyword_trend", {
        "marketplace": marketplace,
        "keyword": keyword,
        "metrics": TREND_METRICS,
    })
    series = payload.get("series", {})
    if not series.get("searchVolume"):
        raise ServiceError(f"关键词「{keyword}」未收录或无搜索量数据，换个词试试")
    return payload


def fetch_products(client: SellerSpriteMCP, keyword: str, marketplace: str, asin_limit: int) -> dict:
    page_size = max(1, min(int(asin_limit), 100))
    payload, _ = client.call_tool("asin_list", {
        "marketplace": marketplace,
        "keyword": keyword,
        "matchType": "PHRASE",
        "page": {"cursor": 0, "size": page_size},
    })
    items = _find_list(payload)
    total = payload.get("total")
    if total is None:
        total = payload.get("totalCount")
    has_more = payload.get("hasMore")
    return {"items": items, "total": total, "has_more": has_more, "raw_keys": list(payload.keys())}


def fetch_reviews(client: SellerSpriteMCP, asin: str, marketplace: str, limit: int) -> dict:
    payload, _ = client.call_tool("asin_review_list", {
        "marketplace": marketplace,
        "asin": asin,
        "limit": max(1, min(int(limit), 100)),
    })
    reviews = _find_list(payload)
    return {
        "reviews": reviews,
        "collection_status": payload.get("collectionStatus"),
        "coverage": f"{payload.get('coverageStartDate')} ~ {payload.get('coverageEndDate')}",
        "total_stored": payload.get("totalStoredReviewCount"),
    }


def _market_stats(products: list) -> dict:
    prices = [p for p in (_as_number(_first(item, "price", "currentPrice", "buyBoxPrice")) for item in products) if p]
    ratings = [r for r in (_as_number(_first(item, "rating", "avgRating", "star")) for item in products) if r]
    brands = Counter(str(_first(item, "brand", "brandName", default="未知")) for item in products)
    launch_months = Counter(
        str(_first(item, "launchDate", "firstAvailableDate", "listingDate", default=""))[:7]
        for item in products if _first(item, "launchDate", "firstAvailableDate", "listingDate")
    )
    total_sales = sum(
        (_as_number(_first(item, "sales", "totalSales", "monthlySales", "last30DaysSales")) or 0)
        for item in products
    )
    return {
        "count": len(products),
        "price_min": round(min(prices), 2) if prices else None,
        "price_median": round(statistics.median(prices), 2) if prices else None,
        "price_max": round(max(prices), 2) if prices else None,
        "avg_rating": round(statistics.mean(ratings), 3) if ratings else None,
        "top_brands": brands.most_common(5),
        "launch_months": launch_months.most_common(6),
        "total_sales_sample": int(total_sales),
    }


def execute(params: dict, client=None) -> dict:
    """主入口。params: keyword, marketplace, asin_limit, review_asins, review_limit"""
    keyword = (params.get("keyword") or "").strip()
    if not keyword:
        raise ServiceError("keyword 不能为空，请提供核心词或产品描述")

    marketplace = (params.get("marketplace") or "US").upper()
    asin_limit = int(params.get("asin_limit") or 50)
    review_asins_n = int(params.get("review_asins") or 3)
    review_limit = int(params.get("review_limit") or 50)

    mcp = make_client(params, client)

    # 1. 核心词趋势
    trend = keyword_trend(mcp, keyword, marketplace)
    series = trend.get("series", {})

    # 2. ASIN 商品池
    products_result = fetch_products(mcp, keyword, marketplace, asin_limit)
    products = products_result["items"]

    # 3. 头部评论样本（按评论数/销量挑父体）
    def _review_rank(item):
        rc = _as_number(_first(item, "reviewCount", "reviews", "ratings")) or 0
        return rc

    review_candidates = sorted(products, key=_review_rank, reverse=True)[:review_asins_n]
    reviews_by_asin = {}
    for item in review_candidates:
        asin = _first(item, "parentAsin", "asin", "id")
        if asin:
            try:
                reviews_by_asin[str(asin)] = fetch_reviews(mcp, str(asin), marketplace, review_limit)
            except ServiceError:
                reviews_by_asin[str(asin)] = {"reviews": []}  # 评论拉取失败不阻塞主流程

    stats = _market_stats(products)

    # ── 组装 markdown ──
    from _four_dimensions import extract_latest, series_start_month
    latest_volume = extract_latest(series.get("searchVolume"))
    yearly_growth = extract_latest(series.get("yearlyGrowth"))
    three_month_growth = extract_latest(series.get("threeMonthGrowth"))
    purchase_rate = extract_latest(series.get("purchaseRate"))

    lines = [f"## 📊 市场调研：{keyword}（{marketplace}）", ""]

    lines.append("### 核心词趋势")
    lines.append("")
    lines.append("| 指标 | 数值 |")
    lines.append("|:-----|-----:|")
    if latest_volume is not None:
        lines.append(f"| 最新月搜索量 | {int(latest_volume):,} |")
    if purchase_rate is not None:
        lines.append(f"| 购买率 | {purchase_rate:.2%} |")
    if yearly_growth is not None:
        lines.append(f"| 同比增长 | {yearly_growth:+.1%} |")
    if three_month_growth is not None:
        lines.append(f"| 近三月增长 | {three_month_growth:+.1%} |")
    start_month = series_start_month(series.get("searchVolume"))
    if start_month:
        lines.append(f"| 词起量月份 | {start_month} |")
    lines.append("")

    lines.append("### 市场概览（ASIN 池样本）")
    lines.append("")
    total_note = f"（服务端报告总数 {products_result['total']}）" if products_result["total"] is not None else ""
    lines.append(f"- 抓取 ASIN 数：{stats['count']} {total_note}")
    if stats["price_median"] is not None:
        lines.append(f"- 价格带：${stats['price_min']} ~ ${stats['price_max']}（中位数 ${stats['price_median']}）")
    if stats["avg_rating"] is not None:
        lines.append(f"- 平均评分：{stats['avg_rating']}")
    if stats["top_brands"]:
        brand_str = "、".join(f"{b}({n})" for b, n in stats["top_brands"])
        lines.append(f"- 品牌分布 Top5：{brand_str}")
    if stats["launch_months"]:
        month_str = "、".join(f"{m}({n})" for m, n in stats["launch_months"])
        lines.append(f"- 上架月份分布：{month_str}")
    lines.append("")

    if products:
        lines.append("### 商品池样本（按相关性排序）")
        lines.append("")
        lines.append("| # | ASIN | 标题 | 价格 | 评分 | 评论数 |")
        lines.append("|:-:|:-----|:-----|-----:|-----:|-----:|")
        for index, item in enumerate(products[:10], 1):
            asin = str(_first(item, "asin", "id", default="-"))
            title = str(_first(item, "title", "name", default="-"))[:40]
            price = _first(item, "price", "currentPrice", default="-")
            rating = _first(item, "rating", "avgRating", default="-")
            rc = _first(item, "reviewCount", "reviews", default="-")
            lines.append(f"| {index} | {asin} | {title} | {price} | {rating} | {rc} |")
        lines.append("")

    if reviews_by_asin:
        lines.append("### 头部商品评论样本（供 Agent 做主题归纳）")
        lines.append("")
        for asin, bundle in reviews_by_asin.items():
            reviews = bundle.get("reviews", []) if isinstance(bundle, dict) else []
            status = bundle.get("collection_status") if isinstance(bundle, dict) else None
            coverage = bundle.get("coverage") if isinstance(bundle, dict) else None
            total_stored = bundle.get("total_stored") if isinstance(bundle, dict) else None
            note_parts = []
            if total_stored is not None:
                note_parts.append(f"库存 {total_stored} 条")
            if status and status != "FULL":
                note_parts.append(f"采集状态 {status}")
            if coverage:
                note_parts.append(f"覆盖 {coverage}")
            note = f"（{'；'.join(note_parts)}）" if note_parts else ""
            lines.append(f"**{asin}**（返回 {len(reviews)} 条{note}）：")
            for review in reviews[:8]:
                if not isinstance(review, dict):
                    continue
                star = _first(review, "star", "rating", "score", default="?")
                text = str(_first(review, "content", "text", "review", "title", default=""))[:60]
                if text:
                    vine = " [Vine]" if review.get("vine") else ""
                    lines.append(f"- [{star}星{vine}] {text}")
            lines.append("")

    billing_note = mcp.billing_note()
    if billing_note:
        lines.append(f"\n---\n{billing_note}")

    return {
        "success": True,
        "markdown": "\n".join(lines),
        "data": {
            "keyword": keyword,
            "marketplace": marketplace,
            "trend": {"series": series, "date_range": trend.get("dateRange")},
            "market_stats": stats,
            "products": products,
            "products_total": products_result["total"],
            "reviews": reviews_by_asin,
        },
    }
