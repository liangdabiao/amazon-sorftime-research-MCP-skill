#!/usr/bin/env python3
"""利润核算服务（纯本地计算，不调外部接口）"""

from _errors import ServiceError
from _profit import calc_profit, format_profit_markdown


def execute(params: dict, client=None) -> dict:
    price = params.get("price")
    if price is None:
        raise ServiceError("price 不能为空（美元售价），如 --price 22.99")
    price = float(price)

    cost_cny = params.get("cost_cny")
    cost_usd = params.get("cost_usd")
    fx_rate = float(params.get("fx") or 7.2)

    if cost_usd is not None:
        cost_usd = float(cost_usd)
    elif cost_cny is not None:
        cost_usd = float(cost_cny) / fx_rate
    else:
        raise ServiceError("采购成本缺失：请提供 --cost-cny（人民币）或 --cost-usd")

    result = calc_profit(
        price=price,
        cost_usd=cost_usd,
        referral_rate=float(params.get("referral_rate") or 15.0),
        fba_fee=float(params.get("fba_fee") or 0.0),
        first_mile_usd=float(params.get("first_mile") or 0.0),
        cpc=float(params.get("cpc") or 0.0),
        conversion=float(params.get("conversion") or 0.10),
    )

    markdown = format_profit_markdown(
        result,
        cost_cny=cost_cny,
        fx_rate=fx_rate if cost_cny is not None else None,
    )

    return {
        "success": True,
        "markdown": markdown,
        "data": {"profit": result},
    }
