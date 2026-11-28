# 安装指南（独立发布 / 依赖安装）

本技能可独立发布。它是**编排层**，部分命令依赖同目录下的 1688 技能族成员。

## ⚠️ 发布打包须知

`workspace/` 目录存放**用户本机密钥**（`.1688-AK/.sellersprite.json`）。打包发布时**必须排除** `workspace/`，
否则会把你的密钥随技能分发出去。

## 1. 安装本技能

将本技能目录（`1688-xuanpin-sourcing/`）解压/克隆到 Agent 的 skills 目录：

```
<你的Agent根>/.agents/skills/1688-xuanpin-sourcing/
```

## 2. 安装必需依赖（三选一缺即报错）

| 依赖 | 被谁使用 | 下载地址（1688 Skill Hub 社区） |
|------|---------|------|
| 1688-product-find | `sourcing` 文字搜/图搜 | https://wry-manatee-359.convex.site/api/v1/download?slug=1688-product-find |
| 1688-source-suppliers | `sourcing` 找工厂 | https://wry-manatee-359.convex.site/api/v1/download?slug=1688-source-suppliers |
| 1688-sourcing-inquiry | `inquiry` 批量询盘 | https://wry-manatee-359.convex.site/api/v1/download?slug=1688-sourcing-inquiry |

每个依赖下载后解压到**与本技能同级**的目录：

```
<你的Agent根>/.agents/skills/
├── 1688-xuanpin-sourcing/     ← 本技能
├── 1688-product-find/         ← 依赖
├── 1688-source-suppliers/     ← 依赖
└── 1688-sourcing-inquiry/     ← 依赖
```

> 目录发现规则：本技能按自身位置的**上一级目录**寻找兄弟技能（`{本技能目录}/../1688-product-find`）。
> 若你的目录结构不同，可用环境变量 `SKILLS_FAMILY_ROOT` 显式指定技能族根目录。

依赖技能的 Python 依赖（requests、keyring、Pillow）请按各自 requirements.txt 安装：
`pip install -r <依赖技能>/requirements.txt`

## 3. 配置密钥（各自一次性）

### 3.1 本技能：卖家精灵 MCP 密钥

1. 登录卖家精灵，进入 **MCP 密钥管理** 页面获取密钥（32 位十六进制）
2. 执行：`python cli.py configure YOUR_KEY`
3. 验证：`python cli.py configure`（无参数，含连通性探测）

⚠️ 本技能默认连接 MCP **v2**（`https://mcp.sellersprite.com/v2/mcp`）。v1 已于 2026-12-08 下线。

### 3.2 依赖技能：1688 AK

在**每个依赖技能**内分别配置 1688 AK（产品名/供应商/询盘各一套存储，互不共享）：

```bash
cd <依赖技能目录> && python cli.py configure YOUR_1688_AK
```

AK 在 1688 Skill Hub 【 https://clawhub.1688.com/ 】 「我的 AK」页面获取。本技能桥接调用时会按以下顺序自动发现并注入：
环境变量 `ALI_1688_AK` → `~/workspace/.1688-AK/.ak_store.json` → 依赖技能目录内存储 → `~/.openclaw/openclaw.json`。

## 4. 就绪自检

```bash
python cli.py check
```

- `data.core_ready = true`：卖家精灵连通 + 三个依赖全部在位，可跑全链路
- 缺依赖时 check 会列出缺失项及下载地址

## 5. 验证安装（建议跑一遍最小用例）

```bash
python cli.py profit_calc --price 22.99 --cost-cny 7 --fba-fee 4.55 --cpc 0.8   # 纯本地，不耗配额
python cli.py keyword_analysis --keyword "board game"                            # 耗卖家精灵配额 3 次
python cli.py sourcing --keyword "桌游配件收纳垫"                                  # 耗 1688 家族 AK，不耗卖家精灵
```
