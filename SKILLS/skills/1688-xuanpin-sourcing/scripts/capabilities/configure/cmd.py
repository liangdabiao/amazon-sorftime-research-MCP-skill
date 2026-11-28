#!/usr/bin/env python3
"""卖家精灵密钥配置 CLI 入口"""

COMMAND_NAME = "configure"
COMMAND_DESC = "配置卖家精灵 MCP 密钥"

import argparse
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..')))

from _output import make_output, print_output, print_error
from capabilities.configure import service


def main():
    parser = argparse.ArgumentParser(description="配置卖家精灵 MCP 密钥")
    parser.add_argument("key", nargs="?", help="卖家精灵 MCP 密钥（不传则查看状态）")
    parser.add_argument("--clear", action="store_true", help="清除已保存的密钥")
    parser.add_argument("--endpoint", default=None, help="自定义 MCP endpoint（默认 v2）")
    args = parser.parse_args()

    try:
        if args.clear:
            removed = service.clear_key()
            markdown = "✅ 卖家精灵密钥已清除。" if removed else "当前无已保存的密钥。"
            print_output(make_output(True, markdown, {"cleared": removed}))
            return

        if not args.key:
            print_output(service.status_markdown())
            return

        error = service.validate_key(args.key)
        if error:
            print_output(make_output(False, f"❌ {error}", {"configured": False}))
            return

        if service.save_key(args.key, args.endpoint):
            probe = service.probe_connectivity(args.key, args.endpoint)
            conn_line = (
                f"MCP 服务连接正常: {probe['server']}"
                if probe["ok"]
                else f"⚠️ 连接失败：{probe['error']}"
            )
            print_output(make_output(
                True,
                f"✅ 卖家精灵密钥已保存: `{service.mask_key(args.key)}`\n- {conn_line}",
                {"configured": True, "reachable": probe["ok"]},
            ))
        else:
            print_output(make_output(False, "❌ 密钥写入失败，请检查目录权限", {"configured": False}))
    except Exception as error:
        print_error(error)


if __name__ == "__main__":
    main()
