---
name: 1688-xuanpin-sourcing
description: |
  亚马逊×1688 跨境选品寻源编排技能。用卖家精灵 MCP（v2）做市场调研（核心词趋势/ASIN 商品池/头部评论），
  四维度看词（流量等级/蓝海度/ABA前三垄断度/相关性），本地算账（毛利率/保本ACoS/CPC上限），
  再编排本机已装的 1688 技能族：product-find 找货（文字搜/图搜）、source-suppliers 找工厂、
  sourcing-inquiry 批量询盘，最后出图案设计简报。对应「查词→看词→算利润→找货→询盘→出图→下单」全链路，
  下单/付钱等资金动作由人拍板。
  触发词：选品调研、市场调研、查词、看词、蓝海、垄断度、ABA、算利润、保本ACoS、跨境选品、亚马逊选品、
  卖家精灵、1688找货、找工厂、询盘询价、设计简报、全链路选品。
  不触发场景：单纯搜商品浏览 → 1688-product-find；单纯找供应商 → 1688-source-suppliers；
  购物车/下单支付 → 1688-utp-shopping；线下采购单管理 → 1688-88syt。
metadata: {"openclaw": {"emoji": "🧭", "requires": {"bins": ["python3"], "pythonPackages": ["requests>=2.28.0"]}, "primaryEnv": "SELLERSPRITE_SECRET_KEY", "dependencies": {"required": ["1688-product-find", "1688-source-suppliers", "1688-sourcing-inquiry"], "optional": [], "note": "三个必需依赖均为 1688 技能族成员，须与本技能装在同一 .agents/skills/ 目录下（兄弟目录），安装指引见 README.md 与 references/install-guide.md；另需卖家精灵 MCP 密钥（primaryEnv）与本机已装依赖技能各自完成 AK 配置"}}}
---

# 1688-xuanpin-sourcing（亚马逊×1688 选品寻源编排）

统一入口：`python3 {baseDir}/cli.py <command> [options]`

## 🔴 依赖技能（安装前必读）

本技能是**编排层**，`sourcing` / `inquiry` 两个命令通过子进程调用兄弟技能 CLI，**缺一不可**。
依赖须与本技能装在**同一 skills 目录**下（本技能按自身目录的上一级寻找兄弟目录）：

| 依赖技能 | 被哪些命令使用 | 用途 |
|---------|--------------|------|
| **1688-product-find** | `sourcing` | 1688 文字搜/以图搜找货 |
| **1688-source-suppliers** | `sourcing` | 1688 供应商/工厂查询 |
| **1688-sourcing-inquiry** | `inquiry` | 1688 批量采购询盘（写操作） |

安装方式（从 1688 Skill Hub 社区下载，解压到本技能同级的 `.agents/skills/` 目录）：

```
1688-product-find      → https://wry-manatee-359.convex.site/api/v1/download?slug=1688-product-find
1688-source-suppliers  → https://wry-manatee-359.convex.site/api/v1/download?slug=1688-source-suppliers
1688-sourcing-inquiry  → https://wry-manatee-359.convex.site/api/v1/download?slug=1688-sourcing-inquiry
```

完整安装/配置步骤见 [README.md](README.md) 与 [references/install-guide.md](references/install-guide.md)。

**就绪自检**：装完依赖并配置 AK 后运行 `cli.py check`，`data.core_ready = true` 即核心链路就绪；
缺依赖时 `sourcing` / `inquiry` 会直接报错并附对应下载链接，不会半路失败。

鉴权前置（各自一次性配置）：
- 本技能：卖家精灵 MCP 密钥（`cli.py configure YOUR_KEY`）
- 三个依赖技能：1688 AK（在各依赖技能内运行其 `configure YOUR_AK`；本技能桥接时会自动发现并注入）

## 技能定位

本技能是**编排层**：上游接卖家精灵 MCP v2（市场数据），下游调度同目录已装的 1688 技能族 CLI（找货/找厂/询盘），
把「参考打法」里的选品流程固化为一条条可复现的命令。

```
卖家精灵 MCP v2 ──► market_research（市场调研）
                └─► keyword_analysis（四维度看词）
本地公式      ──► profit_calc（算账/保本ACoS）
1688 技能族   ──► sourcing（product-find 找货 + source-suppliers 找厂，合并候选工厂表）
              └─► inquiry（sourcing-inquiry 批量询盘，写操作）
模板生成      ──► design_brief（图案设计简报）
一键串联      ──► full_pipeline（默认询盘只备好参数，确认后才发）
```

## 三条铁律

1. **不编造数据**：卖家精灵/1688 查不到的信息，输出「需询问」，禁止编造价格、认证、工厂资质。1688 页面查不到 CPC 等认证时，候选工厂表必须走「待询价确认清单」，不能写成「有认证」。
2. **写操作须确认**：`inquiry`（发询盘）与 `full_pipeline --send-inquiry` 是写操作——Agent 必须先向用户复述询盘参数并获明确确认后执行；`full_pipeline` 默认只备好询盘参数不发送。
3. **人负责拍板**：选词、找厂、出图、询盘交给 Bot；确认方案、下单、付钱、加微信联系工厂必须由人来。

**计费透明**：卖家精灵 MCP v2 每次调用都计费。输出末尾的「💰 卖家精灵额度」行（本次扣 N 次 / 剩余 M 次）必须原样转述给用户，不得省略。

## 命令速查

| 命令 | 说明 | 示例 |
|------|------|------|
| `configure` | 配置卖家精灵密钥 | `cli.py configure YOUR_KEY`（无参数=查看状态+连通性探测） |
| `check` | 健康检查（密钥+兄弟技能） | `cli.py check` |
| `market_research` | 市场调研：词趋势+ASIN池+头部评论 | `cli.py market_research --keyword "board game"` |
| `keyword_analysis` | 四维度看词 | `cli.py keyword_analysis --keyword "board game"` |
| `profit_calc` | 算账：毛利率/保本ACoS/CPC上限 | `cli.py profit_calc --price 22.99 --cost-cny 7 --fba-fee 4.55 --cpc 0.8` |
| `sourcing` | 1688 找货找厂编排 | `cli.py sourcing --keyword "桌游配件收纳垫" [--image 图片URL]` |
| `inquiry` | 批量询盘（写操作） | `cli.py inquiry --offer-name "垫" --count 300 --demand "..."` |
| `design_brief` | 图案设计简报 | `cli.py design_brief --product "桌游垫" --theme "太空探险"` |
| `full_pipeline` | 一键全链路 | `cli.py full_pipeline --keyword "board game" --price 22.99 --cost-cny 7 ...` |

## 执行前置（首次命中能力时必须）

首次执行命令前先完整阅读对应 reference；同一会话后续调用可复用。

| 命令 | 执行前必读 |
|------|-----------|
| `configure` | `references/capabilities/configure.md` |
| `market_research` | `references/capabilities/market_research.md` |
| `keyword_analysis` | `references/capabilities/keyword_analysis.md` |
| `profit_calc` | `references/capabilities/profit_calc.md` |
| `sourcing` | `references/capabilities/sourcing.md` |
| `inquiry` | `references/capabilities/inquiry.md` |
| `design_brief` | `references/capabilities/design_brief.md` |

## 标准流程（对应参考打法）

1. **查市场**：`market_research --keyword <核心词>` —— 拿月搜量、购买率、增长率、ASIN 池、价格带、品牌分布、头部评论样本
2. **看词**：`keyword_analysis --keyword <核心词>` —— 流量等级 S/A/B/C/D + 蓝海度 + ABA 前三垄断度；**相关性由 Agent 判**（CLI 已给标题样本）
3. **算账**：`profit_calc --price ... --cost-cny ... --fba-fee ... --cpc ...` —— 先算保本 ACoS，再看 CPC 撑不撑得住；**算不清账不要去找厂**
4. **找货**：`sourcing --keyword "<中文品名+材质+尺寸>"` —— 商品池 + 候选工厂表 + 待询价确认清单
5. **询盘**：复述参数获用户确认后 `inquiry ...`（写操作）；供应商回复在 1688 后台查看
6. **出图**：`design_brief ...` 生成提示词骨架与检查清单，用内置图像生成工具或外部视觉 Bot 出初稿，逐张过检查清单
7. **下单**：人工加工厂微信、拍板数量与价格——Bot 不做资金动作

## 输出规范

- 直接输出 `markdown` 字段，Agent 分析追加在后面，不得混入
- 每次输出的「💰 卖家精灵额度」计费行须原样转述
- 各环节 Agent 应补的分析：市场调研→评论主题归纳（好评/差评方向）；看词→相关性判断；找货→采购方案与 SKU 规格表；全链路→总结与风险提示

## 异常处理

输出 `success: false` 时先原样输出 `markdown`，再按下表处理（详见 `references/common/error-handling.md`）：

| markdown 关键词 | Agent 动作 |
|----------------|-----------|
| "密钥未配置" / "401" / "403" | 引导运行 `cli.py configure YOUR_KEY`（密钥在卖家精灵 MCP 密钥管理页获取） |
| "限流" / "429" | 建议 1-2 分钟后重试 |
| "未收录" / "无搜索量数据" | 换词重试；确认站点（--marketplace） |
| "兄弟技能 … 未安装" | 按报错中的下载链接安装对应依赖（见 references/install-guide.md），装在同目录后重跑 `cli.py check` |
| "超时" | 稍后重试或缩小 --asin-limit / --review-limit |
| 卖家精灵 MCP v1 下线提示 | 本技能默认走 v2 endpoint，若用户自行改回 v1 需提醒迁移 |
