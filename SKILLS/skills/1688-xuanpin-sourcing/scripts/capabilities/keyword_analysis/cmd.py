#!/usr/bin/env python3
"""四维度看词 CLI 入口"""

COMMAND_NAME = "keyword_analysis"
COMMAND_DESC = "四维度看词：流量等级/蓝海度/ABA垄断度/相关性素材"

import argparse
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..')))

from _output import make_output, print_output, print_error
from capabilities.keyword_analysis import service


def main():
    parser = argparse.ArgumentParser(description="四维度看词")
    parser.add_argument("--keyword", "-k", required=True, help="核心词（英文）")
    parser.add_argument("--marketplace", "-m", default=None, help="站点代码（默认 US）")
    args = parser.parse_args()

    try:
        result = service.execute({
            "keyword": args.keyword,
            "marketplace": args.marketplace,
        })
        print_output(result)
    except Exception as error:
        print_error(error)


if __name__ == "__main__":
    main()
