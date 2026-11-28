#!/usr/bin/env python3
"""批量采购询盘 CLI 入口（写操作——SKILL.md 规定 Agent 须先获得用户确认再执行）"""

COMMAND_NAME = "inquiry"
COMMAND_DESC = "1688批量采购询盘（写操作，须用户确认后执行）"

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..')))

from _output import make_output, print_output, print_error
from capabilities.inquiry import service


def main():
    parser = argparse.ArgumentParser(description="1688 批量采购询盘")
    parser.add_argument("--offer-name", "-n", default=None, help="商品名称（单条模式）")
    parser.add_argument("--count", "-c", default=None, help="采购数量，纯数字不含单位（单条模式）")
    parser.add_argument("--demand", "-d", default=None, help="采购需求描述（单条模式）")
    parser.add_argument("--items", default=None,
                        help='批量模式：JSON 数组，如 [{"offerName":"垫","count":"300","demand":"0.3厚 天然橡胶+布面"}]')
    args = parser.parse_args()

    params = {}
    if args.items:
        try:
            params["items"] = json.loads(args.items)
        except ValueError:
            print_output(make_output(False, "❌ --items 不是合法 JSON 数组"))
            return
    else:
        params = {
            "offer_name": args.offer_name,
            "count": args.count,
            "demand": args.demand,
        }

    try:
        result = service.execute(params)
        print_output(result)
    except Exception as error:
        print_error(error)


if __name__ == "__main__":
    main()
