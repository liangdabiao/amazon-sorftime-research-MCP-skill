# 1688-xuanpin-sourcing

亚马逊×1688 跨境选品寻源编排技能——把「查词 → 四维度看词 → 算利润 → 1688 找货 → 批量询盘 → 图案设计简报」整条选品链路固化成一条条可复现的命令。

## 它做什么

| 环节 | 命令 | 数据来源 |
|------|------|---------|
| 市场调研（词趋势/ASIN 池/头部评论） | `market_research` | 卖家精灵 MCP v2 |
| 四维度看词（流量等级/蓝海度/ABA前三垄断度/相关性） | `keyword_analysis` | 卖家精灵 MCP v2 |
| 算账（毛利率/保本ACoS/CPC上限） | `profit_calc` | 本地公式（不耗配额） |
| 1688 找货找厂（文字搜/图搜+供应商合并） | `sourcing` | 桥接 1688-product-find + 1688-source-suppliers |
| 批量采购询盘（写操作） | `inquiry` | 桥接 1688-sourcing-inquiry |
| 图案设计简报 | `design_brief` | 本地模板（不耗配额） |
| 一键全链路 | `full_pipeline` | 以上全部（询盘默认只备好参数，确认后才发） |

## 安装（含依赖）

⚠️ 本技能是编排层，`sourcing` / `inquiry` 依赖同目录下的三个 1688 技能族成员：

| 必需依赖 | 用途 | 下载 |
|---------|------|------|
| [1688-product-find](https://wry-manatee-359.convex.site/api/v1/download?slug=1688-product-find) | 1688 找货 | 解压到本技能同级 `.agents/skills/` 目录 |
| [1688-source-suppliers](https://wry-manatee-359.convex.site/api/v1/download?slug=1688-source-suppliers) | 1688 找工厂 | 同上 |
| [1688-sourcing-inquiry](https://wry-manatee-359.convex.site/api/v1/download?slug=1688-sourcing-inquiry) | 1688 批量询盘 | 同上 |

完整步骤（含密钥配置与自检）：**[references/install-guide.md](references/install-guide.md)**

## 密钥（两把，各配一次）

| 密钥 | 用途 | 配置 |
|------|------|------|
| 卖家精灵 MCP 密钥 | 市场数据（按次计费，输出会带额度行） | `python cli.py configure YOUR_KEY` |
| 1688 AK |  clawhub.1688.com ，三个依赖技能各自配置；本技能桥接时自动发现注入 | 在依赖技能目录内 `python cli.py configure YOUR_AK` |

## 快速上手

```bash
python cli.py check                                    # 就绪自检（data.core_ready = true 即可跑全链路）
python cli.py market_research --keyword "board game"   # 市场调研
python cli.py keyword_analysis --keyword "board game"  # 四维度看词
python cli.py profit_calc --price 22.99 --cost-cny 7 --fba-fee 4.55 --cpc 0.8
python cli.py sourcing --keyword "桌游垫 0.3厚 天然橡胶 布面"
python cli.py full_pipeline --keyword "board game" --price 22.99 --cost-cny 7 \
    --offer-name "桌游垫" --count 300 --demand "2色2尺寸"   # 询盘只备好参数，回复确认后再 --send-inquiry
```

## 设计铁律

1. **不编造数据**——卖家精灵/1688 查不到的字段一律输出「需询问」（如工厂 CPC 认证），绝不编造
2. **写操作须确认**——询盘/发单类命令必须先向用户复述参数获明确确认
3. **人负责拍板**——Bot 跑腿（查数据/找厂/出图/询盘），人拍板（选方案/下单/付钱/联系工厂）

## 目录结构

```
1688-xuanpin-sourcing/
├── SKILL.md                  # Agent 入口：意图判断/铁律/流程/异常处理
├── cli.py                    # CLI 统一入口
├── scripts/
│   ├── _mcp_client.py        # 卖家精灵 MCP v2 客户端（streamable HTTP）
│   ├── _bridge.py            # 1688 兄弟技能桥接
│   ├── _four_dimensions.py   # 四维度评级
│   ├── _profit.py            # 利润公式
│   └── capabilities/         # 9 个能力（configure/check/market_research/...）
├── references/               # 能力文档 + 安装指南 + 错误处理
└── tests/testcases.json      # 测试用例
```

## License

MIT-0
