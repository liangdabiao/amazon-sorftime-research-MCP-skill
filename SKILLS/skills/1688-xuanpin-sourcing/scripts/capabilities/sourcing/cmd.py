#!/usr/bin/env python3
"""1688 找货找厂编排 CLI 入口"""

COMMAND_NAME = "sourcing"
COMMAND_DESC = "1688找货编排：文字搜/图搜+供应商合并候选工厂表"

import argparse
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..')))

from _output import make_output, print_output, print_error
from capabilities.sourcing import service


def main():
    parser = argparse.ArgumentParser(description="1688 找货找厂编排")
    parser.add_argument("--keyword", "-k", required=True, help="中文找货描述（品名+材质+尺寸组合）")
    parser.add_argument("--image", "-i", default=None, help="商品图片 URL 或本地路径（可选，触发以图搜同款）")
    parser.add_argument("--limit", "-l", type=int, default=10, help="每路检索返回数量（默认 10）")
    args = parser.parse_args()

    try:
        result = service.execute({
            "keyword": args.keyword,
            "image": args.image,
            "limit": args.limit,
        })
        print_output(result)
    except Exception as error:
        print_error(error)


if __name__ == "__main__":
    main()
