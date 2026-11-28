#!/usr/bin/env python3
"""
卖家精灵 MCP v2 客户端（streamable HTTP）

基于 2026-11 实测验证的协议行为：
- endpoint: https://mcp.sellersprite.com/v2/mcp
- 鉴权: HTTP header `secret-key: <密钥>`
- 握手: initialize（从响应头取 Mcp-Session-Id）→ notifications/initialized → 后续调用带会话头
- 响应: application/json（兼容 text/event-stream 回退解析）
- 工具结果: result.structuredContent 优先，content[0].text(JSON字符串) 兜底；
  计费字段 billing.{chargedUnits, remainingUnits?} 在负载内，须随输出透出（服务端要求告知用户扣费）
"""

import json
from typing import Optional, Tuple

import requests

from _const import (
    HTTP_TIMEOUT,
    SS_MCP_ENDPOINT,
    SS_MCP_PROTOCOL_VERSION,
)
from _errors import ServiceError


class SellerSpriteMCP:
    """卖家精灵 MCP v2 客户端（每次进程运行建立一次会话）"""

    def __init__(self, secret_key: str, endpoint: Optional[str] = None):
        if not secret_key:
            raise ServiceError("卖家精灵密钥未配置，请先运行 `cli.py configure YOUR_KEY`")
        self.secret_key = secret_key
        self.endpoint = endpoint or SS_MCP_ENDPOINT
        self.session_id: Optional[str] = None
        self._initialized = False
        self.server_info: dict = {}
        self.total_charged = 0      # 本次运行累计扣费（计费单位次数）
        self.last_remaining = None  # 最近一次已知的剩余额度

    # ── 底层请求 ────────────────────────────────────────────────────────────
    def _headers(self) -> dict:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "secret-key": self.secret_key,
        }
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        return headers

    def _post(self, payload: dict) -> Tuple[dict, dict]:
        """发送 JSON-RPC 请求，返回 (jsonrpc消息, HTTP响应头)。SSE 响应自动回退解析。"""
        try:
            resp = requests.post(
                self.endpoint,
                headers=self._headers(),
                json=payload,
                timeout=HTTP_TIMEOUT,
            )
        except requests.exceptions.Timeout:
            raise ServiceError("卖家精灵 MCP 请求超时，请稍后重试", retryable=True)
        except requests.exceptions.ConnectionError:
            raise ServiceError("无法连接卖家精灵 MCP 服务，请检查网络", retryable=True)

        if resp.status_code in (401, 403):
            raise ServiceError("卖家精灵密钥无效或未授权（401/403）。请重新获取密钥并运行 `cli.py configure YOUR_KEY`")
        if resp.status_code == 429:
            raise ServiceError("卖家精灵 MCP 限流（429），建议等待 1-2 分钟后重试", retryable=True)
        if resp.status_code >= 500:
            raise ServiceError(f"卖家精灵 MCP 服务异常（HTTP {resp.status_code}），请稍后重试", retryable=True)

        content_type = resp.headers.get("content-type", "")
        body = resp.text

        message = None
        if "text/event-stream" in content_type or body.lstrip().startswith("event:"):
            message = self._parse_sse(body, payload.get("id"))
        else:
            try:
                message = resp.json()
            except ValueError:
                message = self._parse_sse(body, payload.get("id"))

        if message is None:
            raise ServiceError("卖家精灵 MCP 响应解析失败，请稍后重试")
        return message, dict(resp.headers)

    @staticmethod
    def _parse_sse(body: str, want_id) -> Optional[dict]:
        """解析 SSE：取最后一条匹配 id 的 data 行"""
        candidates = []
        for line in body.splitlines():
            line = line.strip()
            if line.startswith("data:"):
                raw = line[5:].strip()
                if not raw or raw == "[DONE]":
                    continue
                try:
                    msg = json.loads(raw)
                except ValueError:
                    continue
                if want_id is None or msg.get("id") == want_id or ("id" not in msg):
                    candidates.append(msg)
        return candidates[-1] if candidates else None

    # ── MCP 协议 ────────────────────────────────────────────────────────────
    def initialize(self) -> dict:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": SS_MCP_PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {"name": "1688-xuanpin-sourcing", "version": "1.0.0"},
            },
        }
        message, headers = self._post(payload)
        if "error" in message:
            err = message["error"]
            raise ServiceError(f"卖家精灵 MCP 握手失败：{err.get('message', err)}")
        self.session_id = headers.get("Mcp-Session-Id") or headers.get("mcp-session-id")
        self.server_info = message.get("result", {}).get("serverInfo", {})
        if self.session_id:
            # initialized 通知（服务端返回空体，忽略）
            try:
                self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})
            except ServiceError:
                pass
        self._initialized = True
        return self.server_info

    def _ensure_ready(self):
        if not self._initialized:
            self.initialize()

    def list_tools(self) -> list:
        self._ensure_ready()
        message, _ = self._post({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        if "error" in message:
            err = message["error"]
            raise ServiceError(f"获取工具清单失败：{err.get('message', err)}")
        return message.get("result", {}).get("tools", [])

    def call_tool(self, name: str, arguments: dict) -> Tuple[dict, Optional[dict]]:
        """
        调用工具，返回 (负载, 计费信息)。

        负载取 result.structuredContent，缺省时解析 content[0].text（JSON 字符串）。
        result.isError=true 时抛 ServiceError（错误信息取负载内 error.message 或原文本）。
        """
        self._ensure_ready()
        payload = {
            "jsonrpc": "2.0",
            "id": 100 + (self.total_charged + 1),
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments},
        }
        message, _ = self._post(payload)
        if "error" in message:
            err = message["error"]
            raise ServiceError(f"工具 {name} 调用失败：{err.get('message', err)}")

        result = message.get("result", {})
        inner = self._extract_payload(result)

        if result.get("isError"):
            err_info = inner.get("error", {}) if isinstance(inner, dict) else {}
            msg = err_info.get("message") if isinstance(err_info, dict) else None
            raise ServiceError(msg or f"工具 {name} 返回错误：{str(inner)[:300]}")

        billing = None
        if isinstance(inner, dict):
            billing = inner.get("billing")
        self._track_billing(billing)
        return inner, billing

    @staticmethod
    def _extract_payload(result: dict):
        structured = result.get("structuredContent")
        if structured is not None:
            return structured
        content = result.get("content") or []
        for block in content:
            if block.get("type") == "text":
                text = block.get("text", "")
                try:
                    return json.loads(text)
                except ValueError:
                    return {"text": text}
        return {}

    # ── 计费跟踪 ────────────────────────────────────────────────────────────
    def _track_billing(self, billing):
        if not isinstance(billing, dict):
            return
        charged = billing.get("chargedUnits")
        if isinstance(charged, (int, float)) and charged > 0:
            self.total_charged += charged
        remaining = billing.get("remainingUnits")
        if isinstance(remaining, (int, float)):
            self.last_remaining = remaining

    def billing_note(self) -> str:
        """服务端要求：告知用户本次扣费/剩余额度。无计费信息时返回空串。"""
        if self.total_charged <= 0 and self.last_remaining is None:
            return ""
        parts = []
        if self.total_charged > 0:
            parts.append(f"本次共扣 {self.total_charged} 次")
        if self.last_remaining is not None:
            parts.append(f"剩余 {self.last_remaining} 次")
        return "💰 卖家精灵额度：" + "，".join(parts)
