#!/usr/bin/env python3
"""四维度看词评级逻辑（阈值来自 _const.py，依据参考方法论 + 文章实测校准）"""

from typing import Optional

from _const import BLUE_OCEAN_THRESHOLD, MONOPOLY_LEVELS, TRAFFIC_LEVELS


def traffic_level(latest_search_volume: Optional[int]) -> str:
    """流量等级：按最新月搜索量评级 S/A/B/C/D"""
    v = latest_search_volume or 0
    for level, threshold in TRAFFIC_LEVELS:
        if v >= threshold:
            return level
    return "D"


def blue_ocean_verdict(asin_count: Optional[int]) -> str:
    """蓝海度：关键词下 ASIN 数量判断（<500 蓝海，参考文章标准）"""
    if asin_count is None:
        return "需询问"
    if asin_count < BLUE_OCEAN_THRESHOLD:
        return f"蓝海（{asin_count} 个 ASIN < {BLUE_OCEAN_THRESHOLD}）"
    if asin_count < 1000:
        return f"适中（{asin_count} 个 ASIN）"
    return f"红海（{asin_count} 个 ASIN ≥ 1000）"


def monopoly_verdict(top3_click_share: Optional[float]) -> str:
    """ABA 前三垄断度：Top3 点击占比判断（占比为 0~1 小数）"""
    if top3_click_share is None:
        return "需询问"
    for label, threshold in MONOPOLY_LEVELS:
        if top3_click_share < threshold:
            return f"{label}（Top3 点击占比 {top3_click_share:.1%}）"
    return f"高垄断（Top3 点击占比 {top3_click_share:.1%}）"


def extract_latest(series: list) -> Optional[int]:
    """从 [{date, value}] 时序中取最后一个非 None 值"""
    if not isinstance(series, list):
        return None
    for point in reversed(series):
        value = point.get("value") if isinstance(point, dict) else None
        if value is not None:
            return value
    return None


def extract_growth(series: list) -> Optional[float]:
    """从 [{date, value}] 增长率时序中取最后一个非 None 值（0~1 小数）"""
    return extract_latest(series)


def series_start_month(series: list) -> Optional[str]:
    """首个非 0/非 None 值的月份（判断词起量时间）"""
    if not isinstance(series, list):
        return None
    for point in series:
        value = point.get("value") if isinstance(point, dict) else None
        if value:
            return point.get("date")
    return None
