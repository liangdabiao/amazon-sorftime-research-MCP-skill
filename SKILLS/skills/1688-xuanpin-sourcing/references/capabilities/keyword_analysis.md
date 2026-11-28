# Capability: keyword_analysis（四维度看词）

## 四维度定义与阈值（`_const.py` 可调）

| 维度 | 数据来源 | 判定 |
|------|---------|------|
| **流量等级** | `keyword_trend` 最新月搜量 | S ≥10万 / A ≥3万 / B ≥5千 / C ≥1千 / D <1千 |
| **蓝海度** | `asin_list` ASIN 数量 | < 500 蓝海（文章标准）；500~1000 适中；≥1000 红海 |
| **ABA 前三垄断度** | `keyword_aba_list` 的 monopolyClickRate | < 40% 低垄断；40~60% 中垄断；≥ 60% 高垄断 |
| **相关性** | `asin_list` Top10 标题样本 | **由 Agent 判**：逐条判断标题与词的语义一致性，统计占比给结论 |

阈值依据参考方法论 + 实测校准（月搜 6,969 → B 级）。服务端未显式返回总数时，蓝海度按首屏 100 条样本口径标注。

## CLI 调用

```bash
python3 {baseDir}/cli.py keyword_analysis --keyword "board game" [--marketplace US]
```

计费：3 次（keyword_trend + asin_list + keyword_aba_list）。

## Agent 加工要求

1. 读取 `data.relevance_samples` 标题样本，逐条判一致性，输出相关性结论（如「8/10 相关」）
2. 结合四维度给整体结论：如「B 级流量 + 蓝海 + 低垄断 → 刚冒头可切入；正式上架前补 ABA 趋势分层」
3. 若某维度输出「需询问」，如实告知该维度本轮未做，不得编造
