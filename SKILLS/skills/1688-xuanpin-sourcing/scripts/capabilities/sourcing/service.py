#!/usr/bin/env python3
"""1688 找货找厂编排服务：调 product-find（文字搜/图搜）+ source-suppliers（供应商），合并候选工厂表"""

from _bridge import require_success, run_skill
from _errors import ServiceError
from _const import SIBLING_SKILLS

# 1688 侧通常拿不到的认证/资质字段——一律「需询问」，禁止编造
ASK_FIELDS = ["CPC/CE 等认证", "检测报告", "定制起订量", "交期", "打样费"]


def _pick(result: dict, *key_path) -> list:
    """从兄弟技能输出中取列表：兼容 data.<key> 与 data.data.<key> 两种嵌套深度"""
    data = result.get("data", {}) or {}
    for depth in (data, data.get("data") or {}):
        if isinstance(depth, dict):
            for key in key_path:
                value = depth.get(key)
                if isinstance(value, list):
                    return value
    return []


def _product_table(products: list, top_n: int = 10) -> str:
    if not products:
        return "（无商品结果）"
    lines = [
        "| # | 商品 | 价格 | 供应商 | 链接 |",
        "|:-:|:-----|-----:|:------|:----:|",
    ]
    for index, item in enumerate(products[:top_n], 1):
        title = str(item.get("title") or item.get("product_name") or "-")[:36]
        price = item.get("price") or "-"
        supplier = str(item.get("supplier") or item.get("company") or "-")[:18]
        url = item.get("detail_url") or item.get("url") or ""
        link = f"[详情]({url})" if url else "-"
        lines.append(f"| {index} | {title} | {price} | {supplier} | {link} |")
    return "\n".join(lines)


def _factory_table(factories: list, products: list) -> str:
    if not factories:
        return "（无供应商结果）"

    def _norm(name):
        return str(name or "").replace("有限公司", "").replace("厂", "").strip()

    product_suppliers = [str(p.get("supplier") or p.get("company") or "") for p in products]

    lines = [
        "### 🏭 候选工厂汇总（供 Agent 进一步组装采购方案）",
        "",
        "| # | 工厂 | 地区 | 等级 | 合作方式 | 月订单 | 命中商品 | 链接 |",
        "|:-:|:-----|:-----|:-----|:------|-----:|:-----|:----:|",
    ]
    for index, factory in enumerate(factories[:10], 1):
        name = factory.get("companyName", "-")
        location = factory.get("location", "-")
        level = factory.get("factoryLevel", "-")
        coop = "、".join(factory.get("cooperationMode") or []) or "-"
        monthly = factory.get("monthlyOrders", "-")
        factory_norm = _norm(name)
        hits = sum(1 for s in product_suppliers if s and (factory_norm in s or s in factory_norm))
        url = factory.get("companyUrl", "")
        link = f"[主页]({url})" if url else "-"
        lines.append(f"| {index} | {name} | {location} | {level} | {coop} | {monthly} | {hits} 款 | {link} |")
    return "\n".join(lines)


def _ask_checklist() -> str:
    lines = ["", "### ❓ 待询价确认清单（1688 页面查不到的信息，一律需询问，禁止编造）"]
    for field in ASK_FIELDS:
        lines.append(f"- {field}")
    return "\n".join(lines)


def execute(params: dict, client=None) -> dict:
    keyword = (params.get("keyword") or "").strip()
    if not keyword:
        raise ServiceError("keyword 不能为空：请提供中文品名/材质/尺寸组合的找货描述")

    image = (params.get("image") or "").strip()
    limit = int(params.get("limit") or 10)

    sections = [f"## 🔍 1688 找货找厂：{keyword}", ""]

    # 1. 文字搜（product-find）
    product_result = run_skill("product_find", ["text_search", "-q", keyword, "-l", str(limit)])
    require_success(product_result, "1688 商品搜索")
    products = _pick(product_result, "similar_products", "products")
    sections.append("### 1688 商品检索结果（文字搜）")
    sections.append("")
    sections.append(_product_table(products))
    sections.append("")

    # 2. 图搜（可选）
    image_products = []
    if image:
        image_result = run_skill("product_find", ["image_search", "-i", image, "-l", str(limit)])
        require_success(image_result, "1688 以图搜同款")
        image_products = _pick(image_result, "similar_products", "products")
        if image_products:
            sections.append("### 1688 以图搜同款结果")
            sections.append("")
            sections.append(_product_table(image_products))
            sections.append("")

    # 3. 供应商
    supplier_result = run_skill("source_suppliers", ["ali_1688_source_suppliers", "--query", keyword])
    require_success(supplier_result, "1688 供应商查询")
    factories = _pick(supplier_result, "factories")

    sections.append(_factory_table(factories, products + image_products))
    sections.append(_ask_checklist())

    all_products = products + image_products
    return {
        "success": True,
        "markdown": "\n".join(sections),
        "data": {
            "keyword": keyword,
            "products": products,
            "image_products": image_products,
            "factories": factories,
        },
    }
