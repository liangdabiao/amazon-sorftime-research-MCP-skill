#!/usr/bin/env python3
"""图案设计简报服务：整合竞品调研要点，生成可直接用于图像生成工具的设计提示词骨架"""

from _errors import ServiceError


def execute(params: dict, client=None) -> dict:
    product = (params.get("product") or "").strip()
    if not product:
        raise ServiceError("product 不能为空：请提供产品名称/品类")

    refs = [r.strip() for r in (params.get("refs") or "").split(",") if r.strip()]
    notes = (params.get("notes") or "").strip()
    theme = (params.get("theme") or "").strip()
    colors = (params.get("colors") or "").strip()  # 如 "#E8DFD0,#2E4057,#C46A4A"

    sections = [f"## 🎨 图案设计简报：{product}", ""]

    sections.append("### 1. 设计输入")
    sections.append(f"- 产品：{product}")
    if theme:
        sections.append(f"- 主题方向：{theme}")
    if refs:
        sections.append("- 竞品参考图：")
        for ref in refs:
            sections.append(f"  - {ref}")
    if notes:
        sections.append(f"- 补充要求：{notes}")
    sections.append("")

    sections.append("### 2. 生成提示词骨架（Agent 按此拼装完整提示词）")
    sections.append("")
    sections.append("```text")
    prompt_lines = [
        "俯视平铺视角，长方形整体构图，",          # 构图
        "画面中线分隔，两侧功能区左右镜像对称，",  # 布局
        f"主题元素：{theme or '<主题描述，须与产品融合，禁止元素堆砌>'}，",
        f"配色：{colors or '<3~4 个主色，带 HEX 色值>'}，",
        "平面印刷效果（禁止 3D 凸起/按钮质感），",
        "画面中部适当留白，",
        "角落放置小号品牌字（拼写须精确校验），",
        "风格：<扁平插画/手绘/极简…>，",
        "禁止任何 IP/卡通形象/影视元素/商标。",
    ]
    sections.extend(prompt_lines)
    sections.append("```")
    sections.append("")

    sections.append("### 3. 出图检查清单（逐张过，不合格重出）")
    for item in [
        "拼写：所有文字逐字符核对",
        "比例：长宽比与实际产品一致（下单尺寸为准）",
        "IP 风险：无任何受保护形象/商标元素",
        "留白：中部不过载",
        "质感：平面印刷，非 3D 凸起",
        "主题融合：元素服务于主题，不做堆砌",
    ]:
        sections.append(f"- [ ] {item}")
    sections.append("")

    sections.append("### 4. 出图执行（任选其一）")
    sections.append("- 本环境内置图像生成工具：把上面骨架拼成完整提示词后直接生成初稿")
    sections.append("- 外部视觉 Bot（Codex / GPT Image 2 / LinkFox）：额度不足时切换备用渠道接着出")
    sections.append("- 局部修改：用原图做局部编辑，不要每次推倒重来")
    sections.append("")
    sections.append("> 差评预防（来自评论分析的常见雷区）：图案与实物不符、比想象中小、卷边不平——出图前与工厂确认印刷工艺与实物一致性。")

    brief = {
        "product": product,
        "theme": theme,
        "colors": colors,
        "refs": refs,
        "notes": notes,
    }
    return {
        "success": True,
        "markdown": "\n".join(sections),
        "data": {"brief": brief},
    }
