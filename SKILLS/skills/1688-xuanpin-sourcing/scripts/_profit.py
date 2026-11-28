#!/usr/bin/env python3
"""利润核算（亚马逊 FBA 口径）

公式约定（详见 references/capabilities/profit_calc.md）：
- 采购价 USD = 采购价 CNY / 汇率
- 平台佣金 = 售价 × 佣金率（默认 15%）
- 广告前毛利 = 售价 - 采购价USD - 佣金 - FBA配送费 - 头程
- 广告前毛利率 = 广告前毛利 / 售价
- 保本 ACoS = 广告前毛利率（广告费恰好吃完全部毛利）
- CPC 上限 = 保本 ACoS × 售价 × 转化率（每点击可承受出价）
- 每单广告成本 = CPC / 转化率；广告后单件利润 = 广告前毛利 - 每单广告成本
"""


def calc_profit(
    price: float,
    cost_usd: float,
    referral_rate: float = 15.0,
    fba_fee: float = 0.0,
    first_mile_usd: float = 0.0,
    cpc: float = 0.0,
    conversion: float = 0.10,
) -> dict:
    price = float(price)
    cost_usd = float(cost_usd)
    referral = price * referral_rate / 100.0
    gross = price - cost_usd - referral - fba_fee - first_mile_usd
    margin = gross / price if price > 0 else 0.0
    breakeven_acos = margin
    cpc_cap = breakeven_acos * price * conversion if price > 0 else 0.0
    ad_cost_per_order = (cpc / conversion) if (cpc > 0 and conversion > 0) else None
    profit_after_ad = (gross - ad_cost_per_order) if ad_cost_per_order is not None else None

    return {
        "price": round(price, 2),
        "cost_usd": round(cost_usd, 2),
        "referral_fee": round(referral, 2),
        "referral_rate": referral_rate,
        "fba_fee": round(fba_fee, 2),
        "first_mile_usd": round(first_mile_usd, 2),
        "gross_profit": round(gross, 2),
        "gross_margin": round(margin, 4),
        "breakeven_acos": round(breakeven_acos, 4),
        "cpc_cap": round(cpc_cap, 2),
        "cpc": cpc,
        "conversion": conversion,
        "ad_cost_per_order": round(ad_cost_per_order, 2) if ad_cost_per_order is not None else None,
        "profit_after_ad": round(profit_after_ad, 2) if profit_after_ad is not None else None,
    }


def format_profit_markdown(p: dict, cost_cny: float = None, fx_rate: float = None) -> str:
    lines = [
        "### 💰 利润核算",
        "",
        "| 项目 | 数值 |",
        "|:-----|-----:|",
    ]
    if cost_cny is not None and fx_rate:
        lines.append(f"| 采购价（¥{cost_cny} ÷ 汇率{fx_rate}） | ${p['cost_usd']:.2f} |")
    else:
        lines.append(f"| 采购价 | ${p['cost_usd']:.2f} |")
    lines.extend([
        f"| 售价 | ${p['price']:.2f} |",
        f"| 平台佣金（{p['referral_rate']}%） | ${p['referral_fee']:.2f} |",
        f"| FBA 配送费 | ${p['fba_fee']:.2f} |",
    ])
    if p["first_mile_usd"]:
        lines.append(f"| 头程运费 | ${p['first_mile_usd']:.2f} |")
    lines.extend([
        f"| **广告前毛利** | **${p['gross_profit']:.2f}** |",
        f"| **广告前毛利率** | **{p['gross_margin']:.1%}** |",
        f"| **保本 ACoS** | **{p['breakeven_acos']:.1%}** |",
    ])
    if p["cpc"]:
        lines.append(f"| CPC（实际） | ${p['cpc']:.2f} |")
    lines.append(f"| **CPC 上限**（保本 ACoS × 售价 × 转化率{p['conversion']:.0%}） | **${p['cpc_cap']:.2f}** |")
    if p["profit_after_ad"] is not None:
        verdict = "✅ 有利润" if p["profit_after_ad"] > 0 else "🔴 亏损"
        lines.append(f"| 广告后单件利润（CPC {p['cpc']:.2f} / 转化率 {p['conversion']:.0%}） | ${p['profit_after_ad']:.2f} {verdict} |")
    if p["cpc"] and p["cpc_cap"] > 0:
        if p["cpc"] <= p["cpc_cap"]:
            lines.append(f"\n> ✅ CPC ${p['cpc']:.2f} ≤ 上限 ${p['cpc_cap']:.2f}，广告开得起来")
        else:
            lines.append(f"\n> 🔴 CPC ${p['cpc']:.2f} > 上限 ${p['cpc_cap']:.2f}，需优化转化率或压低 CPC")
    return "\n".join(lines)
