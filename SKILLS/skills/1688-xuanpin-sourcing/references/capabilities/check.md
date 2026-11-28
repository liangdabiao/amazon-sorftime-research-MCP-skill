# Capability: check（健康检查）

只读，不计费（仅一次 MCP initialize 探测）。

```bash
python3 {baseDir}/cli.py check
```

检查项：
1. 卖家精灵密钥：已配置？MCP 连通（server 名+版本）？
2. 1688 家族 AK：能否从环境变量/本地存储/openclaw.json 发现（桥接调用要用）
3. 五个兄弟技能：CLI 是否在位（product-find / source-suppliers / sourcing-inquiry 必装；shopkeeper / 88syt 可选）

`data.core_ready = true` 表示核心链路（密钥+三兄弟）就绪。
