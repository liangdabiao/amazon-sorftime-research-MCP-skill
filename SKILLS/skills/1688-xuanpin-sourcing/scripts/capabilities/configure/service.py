#!/usr/bin/env python3
"""卖家精灵密钥配置服务"""

import json
import os
from typing import Optional

from _const import (
    DEFAULT_MARKETPLACE,
    ENV_SS_ENDPOINT,
    ENV_SS_KEY,
    SS_MCP_ENDPOINT,
    SS_STORE_FILE,
)
from _errors import ServiceError

ALLOWED_CHARS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-=")


def validate_key(key: str) -> Optional[str]:
    """校验密钥格式，返回错误信息（None 表示合法）"""
    if not key:
        return "密钥不能为空"
    if len(key) < 32:
        return f"密钥长度不足（当前 {len(key)}，需要至少 32 位）"
    if not all(c in ALLOWED_CHARS for c in key):
        return "密钥包含非法字符（仅允许字母、数字、_-）"
    return None


def read_secret() -> Optional[str]:
    """读取密钥：环境变量优先，其次本地存储文件"""
    env_key = os.environ.get(ENV_SS_KEY)
    if env_key:
        return env_key
    try:
        data = json.loads(SS_STORE_FILE.read_text(encoding="utf-8"))
        return data.get("secret_key") or None
    except Exception:
        return None


def read_endpoint() -> str:
    try:
        data = json.loads(SS_STORE_FILE.read_text(encoding="utf-8"))
        return data.get("endpoint") or SS_MCP_ENDPOINT
    except Exception:
        return os.environ.get(ENV_SS_ENDPOINT, SS_MCP_ENDPOINT)


def save_key(key: str, endpoint: Optional[str] = None) -> bool:
    """保存密钥到本地存储文件"""
    try:
        SS_STORE_FILE.parent.mkdir(parents=True, exist_ok=True)
        payload = {"secret_key": key, "endpoint": endpoint or SS_MCP_ENDPOINT}
        SS_STORE_FILE.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return True
    except Exception:
        return False


def clear_key() -> bool:
    """清除密钥文件"""
    try:
        if SS_STORE_FILE.exists():
            SS_STORE_FILE.unlink()
            return True
        return False
    except Exception:
        return False


def probe_connectivity(secret_key: str, endpoint: Optional[str] = None) -> dict:
    """MCP initialize 探测（不计费），返回 {"ok": bool, "server": str, "error": str}"""
    try:
        from _mcp_client import SellerSpriteMCP
        client = SellerSpriteMCP(secret_key, endpoint)
        info = client.initialize()
        return {
            "ok": True,
            "server": f"{info.get('name', '?')} v{info.get('version', '?')}",
            "endpoint": client.endpoint,
        }
    except ServiceError as error:
        return {"ok": False, "server": "", "endpoint": endpoint or SS_MCP_ENDPOINT, "error": error.message}
    except Exception as error:
        return {"ok": False, "server": "", "endpoint": endpoint or SS_MCP_ENDPOINT, "error": str(error)}


def mask_key(key: str) -> str:
    if not key or len(key) < 12:
        return "****"
    return f"{key[:6]}****{key[-4:]}"


def status_markdown() -> dict:
    """无参数 configure：查看状态（含连通性探测）"""
    key = read_secret()
    endpoint = read_endpoint()
    if not key:
        return {
            "success": True,
            "markdown": (
                "卖家精灵密钥未配置。\n\n"
                "请提供密钥后执行：`cli.py configure YOUR_KEY`\n"
                "（密钥在卖家精灵 MCP 密钥管理页面获取）"
            ),
            "data": {"configured": False, "endpoint": endpoint},
        }

    probe = probe_connectivity(key, endpoint)
    source = "环境变量" if os.environ.get(ENV_SS_KEY) else "本地存储"
    if probe["ok"]:
        markdown = (
            f"✅ 卖家精灵密钥已配置: `{mask_key(key)}`（来源: {source}）\n"
            f"- MCP 服务连接正常: {probe['server']}\n"
            f"- Endpoint: {probe['endpoint']}\n"
            f"- 默认站点: {DEFAULT_MARKETPLACE}（可用 --marketplace 切换）"
        )
    else:
        markdown = (
            f"⚠️ 卖家精灵密钥已配置: `{mask_key(key)}`（来源: {source}），但连接失败：\n\n{probe['error']}"
        )
    return {
        "success": True,
        "markdown": markdown,
        "data": {
            "configured": True,
            "reachable": probe["ok"],
            "server": probe.get("server", ""),
            "endpoint": endpoint,
        },
    }
