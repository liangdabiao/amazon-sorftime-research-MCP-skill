#!/usr/bin/env python3
"""利润核算 CLI 入口"""

COMMAND_NAME = "profit_calc"
COMMAND_DESC = "利润核算：毛利率/保本ACoS/CPC上限"

import argparse
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..')))

from _output import make_output, print_output, print_error
from capabilities.profit_calc import service


def main():
    parser = argparse.ArgumentParser(description="利润核算")
    parser.add_argument("--price", "-p", required=True, type=float, help="美元售价，如 22.99")
    parser.add_argument("--cost-cny", type=float, default=None, help="人民币采购价，如 7（与 --cost-usd 二选一）")
    parser.add_argument("--cost-usd", type=float, default=None, help="美元采购价（与 --cost-cny 二选一）")
    parser.add_argument("--fx", type=float, default=7.2, help="人民币汇率（默认 7.2）")
    parser.add_argument("--fba-fee", type=float, default=0.0, help="FBA 配送费（美元）")
    parser.add_argument("--referral-rate", type=float, default=15.0, help="平台佣金率 %%（默认 15）")
    parser.add_argument("--first-mile", type=float, default=0.0, help="头程运费（美元/件）")
    parser.add_argument("--cpc", type=float, default=0.0, help="关键词 CPC（美元）")
    parser.add_argument("--conversion", type=float, default=0.10, help="转化率假设（默认 0.10）")
    args = parser.parse_args()

    try:
        result = service.execute({
            "price": args.price,
            "cost_cny": args.cost_cny,
            "cost_usd": args.cost_usd,
            "fx": args.fx,
            "fba_fee": args.fba_fee,
            "referral_rate": args.referral_rate,
            "first_mile": args.first_mile,
            "cpc": args.cpc,
            "conversion": args.conversion,
        })
        print_output(result)
    except Exception as error:
        print_error(error)


if __name__ == "__main__":
    main()
