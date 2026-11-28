#!/usr/bin/env python3
"""全链路服务：市场调研 → 四维度看词 → 算账 → 1688找货 → 询盘(默认只准备) → 设计简报

复用同一个 MCP 客户端（计费统计合并），询盘为写操作：默认只输出询盘参数（prepare），
须用户明确确认后带 --send-inquiry 重跑才真正提交。
"""

from capabilities.design_brief import service as design_service
from capabilities.inquiry import service as inquiry_service
from capabilities.keyword_analysis import service as keyword_service
from capabilities.market_research import service as market_service
from capabilities.profit_calc import service as profit_service
from capabilities.sourcing import service as sourcing_service
from _errors import ServiceError


def execute(params: dict) -> dict:
    keyword = (params.get("keyword") or "").strip()
    if not keyword:
        raise ServiceError("keyword 不能为空：请提供核心词或产品描述")

    marketplace = (params.get("marketplace") or "US").upper()
    sections = [f"# 🚀 选品寻源全链路报告：{keyword}", ""]

    # 1. 市场调研（显式建一次 client，全链路复用以合并计费统计）
    client = market_service.make_client(params)
    market_result = market_service.execute({
        "keyword": keyword,
        "marketplace": marketplace,
        "asin_limit": int(params.get("asin_limit") or 30),
        "review_asins": int(params.get("review_asins") or 2),
        "review_limit": int(params.get("review_limit") or 30),
    }, client=client)
    sections.append(market_result["markdown"])
    sections.append("")

    # 2. 四维度看词
    keyword_result = keyword_service.execute({"keyword": keyword, "marketplace": marketplace}, client=client)
    sections.append(keyword_result["markdown"])
    sections.append("")

    # 3. 算账（可选，缺采购价时跳过）
    profit_result = None
    if params.get("price") and (params.get("cost_cny") or params.get("cost_usd")):
        profit_result = profit_service.execute({
            "price": params["price"],
            "cost_cny": params.get("cost_cny"),
            "cost_usd": params.get("cost_usd"),
            "fx": params.get("fx"),
            "fba_fee": params.get("fba_fee"),
            "referral_rate": params.get("referral_rate"),
            "first_mile": params.get("first_mile"),
            "cpc": params.get("cpc"),
            "conversion": params.get("conversion"),
        })
        sections.append(profit_result["markdown"])
        sections.append("")
    else:
        sections.append("> 💰 利润核算跳过（未提供 --price 与采购成本）。算清账再找厂——先算保本 ACoS，再看 CPC 撑不撑得住。")
        sections.append("")

    # 4. 1688 找货找厂（中文找货词：优先 --sourcing-keyword，缺省用核心词）
    sourcing_keyword = (params.get("sourcing_keyword") or keyword).strip()
    sourcing_result = sourcing_service.execute({
        "keyword": sourcing_keyword,
        "image": params.get("image"),
        "limit": int(params.get("sourcing_limit") or 10),
    })
    sections.append(sourcing_result["markdown"])
    sections.append("")

    # 5. 询盘（写操作：默认只准备参数）
    inquiry_data = None
    if params.get("offer_name"):
        inquiry_params = {
            "offer_name": params.get("offer_name"),
            "count": params.get("count"),
            "demand": params.get("demand"),
            "items": params.get("inquiry_items"),
        }
        if params.get("send_inquiry"):
            inquiry_result = inquiry_service.execute(inquiry_params)
            sections.append(inquiry_result["markdown"])
            inquiry_data = inquiry_result["data"]
        else:
            prepared = inquiry_service._normalize_items(inquiry_params)
            inquiry_data = {"prepared": prepared, "sent": False}
            sections.append("### 📮 询盘参数已备好（未发送）")
            sections.append("")
            for item in prepared:
                sections.append(f"- {item['offerName']} × {item['count']} — {item['demand']}")
            sections.append("")
            sections.append("> 询盘是**写操作**：确认无误后回复「发送询盘」，或手动执行 "
                           "`cli.py inquiry --offer-name ... --count ... --demand ...`。")
        sections.append("")

    # 6. 设计简报
    design_result = design_service.execute({
        "product": params.get("design_product") or keyword,
        "theme": params.get("design_theme") or "",
        "colors": params.get("design_colors") or "",
        "refs": params.get("design_refs") or "",
        "notes": params.get("design_notes") or "",
    })
    sections.append(design_result["markdown"])

    billing_note = client.billing_note()
    if billing_note:
        sections.append("")
        sections.append("---")
        sections.append(billing_note)

    sections.append("")
    sections.append("> ⚠️ 免责：以上数据来自卖家精灵与 1688 工具返回，具体以平台页面为准。"
                    "下单、付钱、加微信等动作由人来拍板。")

    return {
        "success": True,
        "markdown": "\n".join(sections),
        "data": {
            "market": market_result["data"],
            "keyword_dimensions": keyword_result["data"],
            "profit": profit_result["data"]["profit"] if profit_result else None,
            "sourcing": {
                "products": sourcing_result["data"]["products"],
                "image_products": sourcing_result["data"]["image_products"],
                "factories": sourcing_result["data"]["factories"],
            },
            "inquiry": inquiry_data,
            "design_brief": design_result["data"]["brief"],
        },
    }
