# Capability: profit_calc（利润核算）

纯本地计算，不耗卖家精灵配额。

## 公式

```
采购价USD  = 采购价CNY ÷ 汇率（默认 7.2）
平台佣金   = 售价 × 佣金率（默认 15%）
广告前毛利 = 售价 - 采购价USD - 佣金 - FBA配送费 - 头程
广告前毛利率 = 广告前毛利 ÷ 售价
保本 ACoS  = 广告前毛利率          （广告费恰好吃完全部毛利）
CPC 上限   = 保本ACoS × 售价 × 转化率
每单广告成本 = CPC ÷ 转化率
广告后单件利润 = 广告前毛利 - 每单广告成本
```

## CLI 调用

```bash
python3 {baseDir}/cli.py profit_calc --price 22.99 --cost-cny 7 \
    --fba-fee 4.55 --cpc 0.8 --conversion 0.10 \
    [--cost-usd] [--fx 7.2] [--referral-rate 15] [--first-mile 0]
```

## Agent 加工要求

- **先算账再找厂**：算不清保本 ACoS 就去谈工厂，等于先花钱再想怎么赚回来
- CPC > 上限时给出两条路：优化转化率 / 压 CPC（并量化差多少）
- 头程与 FBA 费不确定时按 0 计算，但须提醒用户补上后再定价格带
