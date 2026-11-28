# Capability: inquiry（批量采购询盘）

⚠️ **写操作**：每次调用都会在 1688 平台创建真实询盘任务。Agent 必须先向用户复述询盘参数
（商品名/数量/需求），获**明确确认**后才能执行；`full_pipeline` 默认只备好参数不发送。

## CLI 调用

```bash
# 单条
python3 {baseDir}/cli.py inquiry --offer-name "桌游配件垫" --count 300 \
    --demand "0.3厚天然橡胶+布面，2色2尺寸"

# 批量
python3 {baseDir}/cli.py inquiry --items '[{"offerName":"垫","count":"300","demand":"..."},{"offerName":"卡牌","count":"500","demand":"..."}]'
```

- `count` 必须纯数字（用户说「300套」传 "300"）
- 底层调用 `1688-sourcing-inquiry` 的 `procurement`（依赖其 AK，桥接自动注入）

## 输出

每条询盘的成功状态 + 任务链接（`data.inquiries[].requirementUrl`）。
供应商报价汇入 1688 后台询盘列表，本技能不代收报价。

## 异常

| markdown 关键词 | 处理 |
|----------------|------|
| "AK 未配置" | 引导先在 `1688-sourcing-inquiry` 中 configure |
| "offerName/count/demand 不能为空" | 按话术向用户追问缺失字段 |
| "限流" | 等待 1-2 分钟重试 |
