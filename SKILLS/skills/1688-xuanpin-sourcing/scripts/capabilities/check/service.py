#!/usr/bin/env python3
"""健康检查服务：卖家精灵连通性 + 1688 兄弟技能可用性"""

import json
from pathlib import Path

from _bridge import get_1688_ak
from _const import REQUIRED_DEPENDENCIES, SKILLS_ROOT, SIBLING_SKILLS, SKILLHUB_DOWNLOAD
from capabilities.configure import service as configure_service

# 兄弟技能检查项说明
_SIBLING_NOTES = {
    "1688-product-find": "文字搜/图搜/比价（sourcing 能力依赖）",
    "1688-source-suppliers": "找供应商/工厂（sourcing 能力依赖）",
    "1688-sourcing-inquiry": "批量询盘（inquiry 能力依赖）",
    "1688-shopkeeper": "选品铺货（可选，需开店绑定）",
    "1688-88syt": "88生意通采购单（可选，需注册服务）",
}


def check_siblings() -> list:
    """检查兄弟技能 CLI 是否存在 + 家族 AK 是否可发现"""
    ak = get_1688_ak()
    rows = []
    for key, slug in SIBLING_SKILLS.items():
        cli_path = SKILLS_ROOT / slug / "cli.py"
        required = slug in REQUIRED_DEPENDENCIES
        rows.append({
            "key": key,
            "slug": slug,
            "installed": cli_path.exists(),
            "cli_path": str(cli_path),
            "required": required,
            "used_by": REQUIRED_DEPENDENCIES.get(slug, ""),
            "note": _SIBLING_NOTES.get(slug, ""),
            "install_url": SKILLHUB_DOWNLOAD.format(slug=slug) if required else "",
        })
    return rows, ak


def execute(params: dict) -> dict:
    """执行健康检查，params 保留扩展位"""
    ss_key = configure_service.read_secret()
    ss_endpoint = configure_service.read_endpoint()

    ss_ok, ss_server, ss_error = False, "", ""
    if ss_key:
        probe = configure_service.probe_connectivity(ss_key, ss_endpoint)
        ss_ok = probe["ok"]
        ss_server = probe.get("server", "")
        ss_error = probe.get("error", "")

    siblings, ak = check_siblings()

    lines = ["## 选品寻源技能状态检查\n"]
    if not ss_key:
        lines.append("- ❌ 卖家精灵密钥未配置 — 运行: `cli.py configure YOUR_KEY`")
    elif ss_ok:
        lines.append(f"- ✅ 卖家精灵 MCP 已连通: {ss_server}")
    else:
        lines.append(f"- ❌ 卖家精灵密钥已配置但连接失败：{ss_error}")

    if ak:
        lines.append("- ✅ 1688 家族 AK 已就绪（桥接调用可注入）")
    else:
        lines.append("- ⚠️ 未发现 1688 家族 AK（找货/询盘桥接可能失败，请先在兄弟技能中 configure）")

    missing_required = [r for r in siblings if r["required"] and not r["installed"]]
    for row in siblings:
        if row["installed"]:
            mark = "✅"
        elif row["required"]:
            mark = "❌"
        else:
            mark = "⭕"  # 可选依赖未装
        lines.append(f"- {mark} {row['slug']} — {row['note']}")
        if not row["installed"] and row["required"]:
            lines.append(f"  ↳ 缺必需依赖（{row['used_by']}）。安装：{row['install_url']} → 解压到本技能同级目录")

    core_ready = ss_ok and not missing_required
    lines.append("\n**✅ 核心链路就绪**" if core_ready else "\n**⚠️ 有问题需处理**")

    return {
        "success": True,
        "markdown": "\n".join(lines),
        "data": {
            "ss_configured": bool(ss_key),
            "ss_reachable": ss_ok,
            "ss_server": ss_server,
            "family_ak_found": bool(ak),
            "missing_required": [r["slug"] for r in missing_required],
            "siblings": siblings,
            "core_ready": core_ready,
        },
    }
