#!/usr/bin/env python3
"""批量采购询盘服务：调 sourcing-inquiry 的 procurement（写操作，Agent 层须先获用户确认）"""

from _bridge import run_skill
from _errors import ServiceError


def _normalize_items(params: dict) -> list:
    """支持单条（--offer-name/--count/--demand）或多条（--items JSON）两种入参"""
    items = params.get("items")
    if items:
        if not isinstance(items, list):
            raise ServiceError("items 必须是数组，每项含 offerName/count/demand")
        normalized = items
    else:
        offer_name = (params.get("offer_name") or "").strip()
        count = params.get("count")
        demand = (params.get("demand") or "").strip()
        if not offer_name:
            raise ServiceError("offerName 不能为空：请问您要采购什么商品？")
        if count in (None, ""):
            raise ServiceError("count 不能为空：请问大概需要采购多少？（纯数字，不含单位）")
        if not demand:
            raise ServiceError("demand 不能为空：请问对商品有什么要求？（价格/材质/交期等）")
        normalized = [{"offerName": offer_name, "count": str(count), "demand": demand}]

    for item in normalized:
        if not all(str(item.get(k, "")).strip() for k in ("offerName", "count", "demand")):
            raise ServiceError(
                f"询盘参数不完整：{item}。每项需要 offerName（商品名）/ count（纯数字数量）/ demand（需求描述）"
            )
        # count 必须纯数字（家族约定）
        if not str(item["count"]).strip().isdigit():
            raise ServiceError(f"count 必须是纯数字（不含单位），当前：{item['count']}")
    return normalized


def execute(params: dict, client=None) -> dict:
    items = _normalize_items(params)
    results = []

    sections = ["## 📮 采购询盘提交结果", ""]
    all_ok = True

    for item in items:
        result = run_skill("inquiry", [
            "procurement",
            "--offerName", item["offerName"],
            "--count", item["count"],
            "--demand", item["demand"],
        ])
        ok = bool(result.get("success"))
        all_ok = all_ok and ok
        data = result.get("data", {}) or {}
        # sourcing-inquiry 返回 data.data.requirementUrl
        requirement_url = (data.get("data") or {}).get("requirementUrl") if isinstance(data, dict) else None
        results.append({
            "offerName": item["offerName"],
            "count": item["count"],
            "demand": item["demand"],
            "success": ok,
            "requirementUrl": requirement_url,
            "raw_markdown": result.get("markdown", ""),
        })
        if ok:
            url_line = f"[查看询盘任务]({requirement_url})" if requirement_url else "（未返回任务链接）"
            sections.append(
                f"✅ **{item['offerName']}** × {item['count']} — {url_line}\n"
                f"   需求：{item['demand']}"
            )
        else:
            sections.append(f"❌ **{item['offerName']}** × {item['count']} 提交失败：\n\n{result.get('markdown','')}")

    sections.append("")
    sections.append("> 供应商报价会汇入 1688 询盘列表，请到 1688 后台查看回复；本技能不代收报价。")

    return {
        "success": all_ok,
        "markdown": "\n".join(sections),
        "data": {"inquiries": results},
    }
