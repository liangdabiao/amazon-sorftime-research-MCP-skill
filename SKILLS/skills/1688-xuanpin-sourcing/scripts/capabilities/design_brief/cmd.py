#!/usr/bin/env python3
"""图案设计简报 CLI 入口"""

COMMAND_NAME = "design_brief"
COMMAND_DESC = "图案设计简报：竞品调研→提示词骨架→检查清单"

import argparse
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..')))

from _output import make_output, print_output, print_error
from capabilities.design_brief import service


def main():
    parser = argparse.ArgumentParser(description="图案设计简报")
    parser.add_argument("--product", "-p", required=True, help="产品名称/品类")
    parser.add_argument("--theme", default="", help="主题方向（如：太空探险/森林动物）")
    parser.add_argument("--colors", default="", help="配色 HEX 值，逗号分隔")
    parser.add_argument("--refs", default="", help="竞品参考图 URL/路径，逗号分隔")
    parser.add_argument("--notes", default="", help="补充要求")
    args = parser.parse_args()

    try:
        result = service.execute({
            "product": args.product,
            "theme": args.theme,
            "colors": args.colors,
            "refs": args.refs,
            "notes": args.notes,
        })
        print_output(result)
    except Exception as error:
        print_error(error)


if __name__ == "__main__":
    main()
