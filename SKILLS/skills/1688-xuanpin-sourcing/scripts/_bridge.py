#!/usr/bin/env python3
"""
1688 兄弟技能 CLI 桥接层

通过子进程调用同目录下已安装的 1688 技能 CLI（product-find / source-suppliers / sourcing-inquiry 等），
解析其标准 JSON 输出 {"success", "markdown", "data"}。

要点：
- 子进程 cwd = 兄弟技能根目录（兄弟技能按 CWD 解析本地 AK 存储）
- 注入 ALI_1688_AK 环境变量（优先级：当前环境 > 各兄弟技能本地存储 > openclaw.json）
- 强制 UTF-8（Windows 控制台 GBK 会把 stdout 搞成乱码）
- stdout 中提取最后一个完整 JSON 对象（容忍 argparse/日志等前置噪声）
"""

import json
import os
import subprocess
import sys
from typing import Optional

from _const import (
    BRIDGE_TIMEOUT,
    REQUIRED_DEPENDENCIES,
    SIBLING_AK_CANDIDATES,
    SIBLING_SKILLS,
    SKILLS_ROOT,
    SKILLHUB_DOWNLOAD,
    OPENCLAW_CONFIG_PATH,
)
from _errors import ServiceError


def get_1688_ak() -> Optional[str]:
    """获取 1688 家族 AK：环境变量 → 兄弟技能本地存储 → openclaw.json"""
    ak = os.environ.get("ALI_1688_AK")
    if ak:
        return ak

    for store in SIBLING_AK_CANDIDATES:
        try:
            data = json.loads(store.read_text(encoding="utf-8"))
            value = data.get("ak")
            if value:
                return value
        except Exception:
            continue

    try:
        config = json.loads(OPENCLAW_CONFIG_PATH.read_text(encoding="utf-8"))
        entry = config.get("skills", {}).get("entries", {}).get("1688-shopkeeper", {})
        value = entry.get("apiKey")
        if value:
            return value
    except Exception:
        pass
    return None


def _extract_json(text: str) -> Optional[dict]:
    """
    从 stdout 中提取标准输出 JSON 对象（含 success/markdown 标志的最外层对象）。

    注意：必须取**最外层**完整对象——从内层嵌套 '{' 解析出的小对象（如
    {"type": "industryCPV"}）不含 success 标志，须跳过继续向前找。
    """
    decoder = json.JSONDecoder()
    for index, ch in enumerate(text):
        if ch != "{":
            continue
        try:
            obj, _ = decoder.raw_decode(text[index:])
        except Exception:
            continue
        if isinstance(obj, dict) and ("success" in obj or "markdown" in obj):
            return obj
    return None


def run_skill(skill_key: str, args: list, timeout: int = None) -> dict:
    """
    调用兄弟技能 CLI。

    skill_key: SIBLING_SKILLS 的键（如 "product_find"）
    args:      命令行参数列表，如 ["text_search", "-q", "保温杯"]
    返回:      兄弟技能的标准 JSON 输出（解析失败时返回合成的 success=false 输出）
    """
    slug = SIBLING_SKILLS.get(skill_key, skill_key)
    skill_dir = SKILLS_ROOT / slug
    cli_path = skill_dir / "cli.py"

    if not cli_path.exists():
        install_line = ""
        if slug in REQUIRED_DEPENDENCIES:
            install_line = (
                f"\n\n本技能的 `{REQUIRED_DEPENDENCIES[slug]}` 依赖它。安装：下载 "
                f"{SKILLHUB_DOWNLOAD.format(slug=slug)} 解压到本技能同级目录，"
                f"详见 references/install-guide.md。"
            )
        return {
            "success": False,
            "markdown": f"❌ 兄弟技能 {slug} 未安装（找不到 {cli_path}）。{install_line}",
            "data": {"missing_skill": slug, "install_url": SKILLHUB_DOWNLOAD.format(slug=slug) if slug in REQUIRED_DEPENDENCIES else None},
        }

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    ak = get_1688_ak()
    if ak:
        env["ALI_1688_AK"] = ak

    try:
        proc = subprocess.run(
            [sys.executable, str(cli_path)] + [str(a) for a in args],
            cwd=str(skill_dir),
            env=env,
            capture_output=True,
            timeout=timeout or BRIDGE_TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "markdown": f"❌ {slug} 调用超时（>{timeout or BRIDGE_TIMEOUT}s），请稍后重试或缩小查询范围",
            "data": {},
        }
    except Exception as error:
        return {
            "success": False,
            "markdown": f"❌ {slug} 调用异常：{type(error).__name__}: {error}",
            "data": {},
        }

    stdout = proc.stdout.decode("utf-8", errors="replace")
    stderr = proc.stderr.decode("utf-8", errors="replace")

    obj = _extract_json(stdout)
    if obj is None or not isinstance(obj, dict) or "success" not in obj:
        return {
            "success": False,
            "markdown": (
                f"❌ {slug} 未返回标准 JSON 输出。\n\n"
                f"stdout 片段: {stdout[:300]}\n"
                f"stderr 片段: {stderr[:300]}"
            ),
            "data": {},
        }
    return obj


def require_success(result: dict, skill_label: str) -> dict:
    """校验兄弟技能返回成功，失败抛 ServiceError（markdown 已是可读错误）"""
    if not result.get("success"):
        raise ServiceError(f"{skill_label}失败：{result.get('markdown', '未知错误')}")
    return result
