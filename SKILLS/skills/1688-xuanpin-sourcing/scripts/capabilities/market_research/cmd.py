#!/usr/bin/env python3
"""市场调研 CLI 入口"""

COMMAND_NAME = "market_research"
COMMAND_DESC = "卖家精灵市场调研：词趋势+ASIN池+头部评论"

import argparse
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..')))

from _output import make_output, print_output, print_error
from capabilities.market_research import service


def main():
    parser = argparse.ArgumentParser(description="卖家精灵市场调研")
    parser.add_argument("--keyword", "-k", required=True, help="核心词或产品描述（英文）")
    parser.add_argument("--marketplace", "-m", default=None, help="站点代码（US/UK/DE/JP...，默认 US）")
    parser.add_argument("--asin-limit", type=int, default=50, help="抓取 ASIN 数上限（默认 50，最大 100）")
    parser.add_argument("--review-asins", type=int, default=3, help="拉评论的头部商品数（默认 3）")
    parser.add_argument("--review-limit", type=int, default=50, help="每个商品拉取评论条数（默认 50）")
    args = parser.parse_args()

    try:
        result = service.execute({
            "keyword": args.keyword,
            "marketplace": args.marketplace,
            "asin_limit": args.asin_limit,
            "review_asins": args.review_asins,
            "review_limit": args.review_limit,
        })
        print_output(result)
    except Exception as error:
        print_error(error)


if __name__ == "__main__":
    main()
