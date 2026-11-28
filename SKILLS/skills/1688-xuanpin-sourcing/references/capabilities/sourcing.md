# Capability: sourcing（1688 找货找厂编排）

## 功能

编排本机兄弟技能（不耗卖家精灵配额）：
1. `1688-product-find text_search` 文字搜商品池（可选 `image_search` 以图搜同款）
2. `1688-source-suppliers ali_1688_source_suppliers` 拉供应商/工厂
3. 合并「候选工厂汇总表」：工厂/地区/等级/合作方式/月订单/命中商品数/主页链接
4. 输出「待询价确认清单」

## CLI 调用

```bash
python3 {baseDir}/cli.py sourcing --keyword "桌游配件收纳垫" \
    [--image 图片URL或路径] [--limit 10]
```

`--keyword` 用**中文品名+材质+尺寸组合**（如「桌游垫 0.3厚 天然橡胶 布面」）；跑几十组检索词时由 Agent 逐组调用。
`--image` 传竞品主图 URL（1688 商品详情页主图可直接复制）。

## 兄弟技能依赖与 AK

- 依赖 `1688-product-find` 与 `1688-source-suppliers`（缺任一即报「兄弟技能未安装」）
- 桥接自动注入 `ALI_1688_AK`（环境变量 → `~/workspace/.1688-AK/.ak_store.json` → 兄弟技能目录 → openclaw.json）

## Agent 加工要求

1. 组装**采购方案**：SKU 规格表（尺寸×颜色×数量）、首选工厂与理由、备选
2. 候选工厂表只汇总工具返回的字段；**CPC/认证/检测报告/定制起订量/交期/打样费一律「需询问」**（走批量询盘问），禁止编造
3. 工厂页面的「收录 N 年 / 响应及时 / 支持打样」标签可作为尽调参考，但不能替代询证
