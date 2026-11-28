# Capability: configure（卖家精灵密钥配置）

## 获取密钥

卖家精灵 **MCP 密钥管理**页面获取（「我的密钥」，一串 32 位十六进制字符）。

## CLI 调用

```bash
# 配置（会做一次 MCP initialize 连通性探测，不计费）
python3 {baseDir}/cli.py configure YOUR_KEY

# 查看状态（无参数）
python3 {baseDir}/cli.py configure

# 清除
python3 {baseDir}/cli.py configure --clear
```

## 存储机制

- 环境变量 `SELLERSPRITE_SECRET_KEY` 优先
- 本地文件 `{skill根}/workspace/.1688-AK/.sellersprite.json`（确定性路径，不依赖 CWD）
- endpoint 可用环境变量 `SELLERSPRITE_MCP_URL` 覆盖；默认 **v2**：`https://mcp.sellersprite.com/v2/mcp`

⚠️ v1（`https://mcp.sellersprite.com/mcp`）2026-12-08 下线。本技能默认 v2，请勿改回 v1。

## 输出

标准 JSON。`configure` 无参数时附带连通性探测结果（server 名称与版本）。
