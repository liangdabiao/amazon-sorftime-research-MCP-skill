#!/usr/bin/env python3
"""
全局常量定义 —— 1688-xuanpin-sourcing
"""

import os
from pathlib import Path

# ── Skill 根目录 ──────────────────────────────────────────────────────────────
SCRIPTS_DIR = Path(os.path.dirname(os.path.abspath(__file__)))   # scripts/
BASE_DIR = SCRIPTS_DIR.parent                                     # skill 根目录（不依赖 CWD）

SKILL_NAME = "1688-xuanpin-sourcing"
SKILL_VERSION = "1.0.0"

# ── 卖家精灵密钥存储（确定性路径：skill 根目录下，不受 CWD 影响）──────────────
def _ak_data_dir() -> Path:
    env_dir = os.environ.get("SS_STORE_DIR")
    if env_dir:
        return Path(env_dir)
    return BASE_DIR / "workspace" / ".1688-AK"

AK_DATA_DIR = _ak_data_dir()
SS_STORE_FILE = AK_DATA_DIR / ".sellersprite.json"   # {"secret_key": "...", "endpoint": "..."}

# 环境变量名（最高优先级密钥来源）
ENV_SS_KEY = "SELLERSPRITE_SECRET_KEY"
ENV_SS_ENDPOINT = "SELLERSPRITE_MCP_URL"

# ── 卖家精灵 MCP v2（v1 将于 2026-12-08 下线，默认直连 v2）───────────────────
SS_MCP_ENDPOINT = "https://mcp.sellersprite.com/v2/mcp"
SS_MCP_PROTOCOL_VERSION = "2025-03-26"

# 支持的亚马逊站点
MARKETPLACES = ["US", "UK", "DE", "FR", "IT", "ES", "JP", "CA", "AU", "MX", "IN", "BR", "AE"]
DEFAULT_MARKETPLACE = os.environ.get("SS_MARKETPLACE", "US")

# ── 1688 兄弟技能桥接 ─────────────────────────────────────────────────────────
SKILLS_ROOT = Path(os.environ.get("SKILLS_FAMILY_ROOT", str(BASE_DIR.parent)))
SIBLING_SKILLS = {
    "product_find": "1688-product-find",       # 文字搜/图搜/链接搜/比价
    "source_suppliers": "1688-source-suppliers",  # 找供应商/工厂
    "inquiry": "1688-sourcing-inquiry",        # 批量询盘
    "shopkeeper": "1688-shopkeeper",           # 选品铺货
    "syt": "1688-88syt",                       # 88生意通采购单
}

# ── 必需依赖声明（独立发布用：缺依赖时报错与 check 输出据此给出安装地址）──────
# install 为空串表示非必需（仅状态感知，不拦截）
SKILLHUB_DOWNLOAD = "https://wry-manatee-359.convex.site/api/v1/download?slug={slug}"
REQUIRED_DEPENDENCIES = {
    "1688-product-find": "sourcing 命令（1688 文字搜/图搜找货）",
    "1688-source-suppliers": "sourcing 命令（1688 供应商/工厂查询）",
    "1688-sourcing-inquiry": "inquiry 命令（1688 批量采购询盘）",
}

# 兄弟技能的 AK 存储候选（用于桥接时注入 ALI_1688_AK 环境变量）
def _sibling_ak_candidates():
    candidates = []
    try:
        candidates.append(Path.home() / "workspace" / ".1688-AK" / ".ak_store.json")
    except Exception:
        pass
    for slug in SIBLING_SKILLS.values():
        candidates.append(SKILLS_ROOT / slug / "workspace" / ".1688-AK" / ".ak_store.json")
        candidates.append(SKILLS_ROOT / slug / ".1688-AK" / ".ak_store.json")
    return candidates

SIBLING_AK_CANDIDATES = _sibling_ak_candidates()
OPENCLAW_CONFIG_PATH = Path(
    os.environ.get("OPENCLAW_CONFIG_DIR", Path.home() / ".openclaw")
) / "openclaw.json"

# ── 超时 ──────────────────────────────────────────────────────────────────────
HTTP_TIMEOUT = 60          # 卖家精灵 MCP 单次请求（评论扩展工具可能较慢）
BRIDGE_TIMEOUT = 180       # 兄弟技能 CLI 子进程超时

# ── 四维度评级阈值（可按需调整，详见 references/capabilities/keyword_analysis.md）
TRAFFIC_LEVELS = [
    ("S", 100000),   # 月搜 ≥ 10万
    ("A", 30000),    # ≥ 3万
    ("B", 5000),     # ≥ 5千
    ("C", 1000),     # ≥ 1千
    ("D", 0),        # < 1千
]
BLUE_OCEAN_THRESHOLD = 500    # 关键词下 ASIN 数 < 500 视为蓝海
MONOPOLY_LEVELS = [
    ("低垄断", 0.40),
    ("中垄断", 0.60),
]  # Top3 点击占比 < 40% 低垄断；40%~60% 中垄断；≥ 60% 高垄断
