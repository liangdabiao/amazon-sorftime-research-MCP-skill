#!/usr/bin/env python3
"""全链路 CLI 入口"""

COMMAND_NAME = "full_pipeline"
COMMAND_DESC = "一键全链路：调研→看词→算账→找货→询盘(默认备好)→设计简报"

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..')))

from _output import make_output, print_output, print_error
from capabilities.full_pipeline import service


def main():
    parser = argparse.ArgumentParser(description="选品寻源全链路")
    parser.add_argument("--keyword", "-k", required=True, help="亚马逊核心词（英文）")
    parser.add_argument("--marketplace", "-m", default=None, help="站点代码（默认 US）")
    parser.add_argument("--asin-limit", type=int, default=30, help="市场调研 ASIN 上限（默认 30，省配额）")
    parser.add_argument("--review-asins", type=int, default=2, help="拉评论的头部商品数（默认 2）")
    parser.add_argument("--review-limit", type=int, default=30, help="每商品评论条数（默认 30）")
    # 算账参数
    parser.add_argument("--price", "-p", type=float, default=None, help="美元售价")
    parser.add_argument("--cost-cny", type=float, default=None, help="人民币采购价")
    parser.add_argument("--cost-usd", type=float, default=None, help="美元采购价")
    parser.add_argument("--fx", type=float, default=None, help="汇率（默认 7.2）")
    parser.add_argument("--fba-fee", type=float, default=None, help="FBA 配送费")
    parser.add_argument("--referral-rate", type=float, default=None, help="佣金率 %%")
    parser.add_argument("--first-mile", type=float, default=None, help="头程运费/件")
    parser.add_argument("--cpc", type=float, default=None, help="CPC")
    parser.add_argument("--conversion", type=float, default=None, help="转化率假设")
    # 找货参数
    parser.add_argument("--sourcing-keyword", default=None, help="1688 中文找货词（缺省用核心词直译）")
    parser.add_argument("--image", default=None, help="1688 以图搜图片 URL/路径")
    parser.add_argument("--sourcing-limit", type=int, default=10, help="找货每路返回数")
    # 询盘参数（写操作，默认只准备）
    parser.add_argument("--offer-name", default=None, help="询盘商品名")
    parser.add_argument("--count", default=None, help="询盘数量（纯数字）")
    parser.add_argument("--demand", default=None, help="询盘需求描述")
    parser.add_argument("--inquiry-items", default=None, help="批量询盘 JSON 数组")
    parser.add_argument("--send-inquiry", action="store_true",
                        help="真正提交询盘（默认只备好参数；写操作须用户已确认）")
    # 设计简报参数
    parser.add_argument("--design-product", default=None, help="设计简报产品名（缺省用核心词）")
    parser.add_argument("--design-theme", default=None, help="设计主题方向")
    parser.add_argument("--design-colors", default=None, help="设计配色 HEX，逗号分隔")
    parser.add_argument("--design-refs", default=None, help="竞品参考图，逗号分隔")
    parser.add_argument("--design-notes", default=None, help="设计补充要求")
    args = parser.parse_args()

    params = {
        "keyword": args.keyword,
        "marketplace": args.marketplace,
        "asin_limit": args.asin_limit,
        "review_asins": args.review_asins,
        "review_limit": args.review_limit,
        "price": args.price,
        "cost_cny": args.cost_cny,
        "cost_usd": args.cost_usd,
        "fx": args.fx,
        "fba_fee": args.fba_fee,
        "referral_rate": args.referral_rate,
        "first_mile": args.first_mile,
        "cpc": args.cpc,
        "conversion": args.conversion,
        "sourcing_keyword": args.sourcing_keyword,
        "image": args.image,
        "sourcing_limit": args.sourcing_limit,
        "offer_name": args.offer_name,
        "count": args.count,
        "demand": args.demand,
        "send_inquiry": args.send_inquiry,
        "design_product": args.design_product,
        "design_theme": args.design_theme,
        "design_colors": args.design_colors,
        "design_refs": args.design_refs,
        "design_notes": args.design_notes,
    }
    if args.inquiry_items:
        try:
            params["inquiry_items"] = json.loads(args.inquiry_items)
        except ValueError:
            print_output(make_output(False, "❌ --inquiry-items 不是合法 JSON 数组"))
            return

    try:
        result = service.execute(params)
        print_output(result)
    except Exception as error:
        print_error(error)


if __name__ == "__main__":
    main()
