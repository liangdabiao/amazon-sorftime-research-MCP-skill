#!/usr/bin/env python3
"""
1688-xuanpin-sourcing —— 亚马逊×1688 跨境选品寻源 CLI 统一入口

用法：
    python cli.py <command> [options]

Commands（更多参数见项目根目录 SKILL.md）:
    market_research   卖家精灵市场调研      python cli.py market_research --keyword "board game"
    keyword_analysis  四维度看词            python cli.py keyword_analysis --keyword "board game"
    profit_calc       利润核算/保本ACoS     python cli.py profit_calc --price 22.99 --cost-cny 7 --fba-fee 4.55
    sourcing          1688找货找厂编排      python cli.py sourcing --keyword "桌游配件垫"
    inquiry           批量采购询盘          python cli.py inquiry --offer-name "垫" --count 300 --demand "..."
    design_brief      图案设计简报          python cli.py design_brief --product "桌游垫"
    full_pipeline     一键全链路            python cli.py full_pipeline --keyword "board game"
    configure         配置卖家精灵密钥      python cli.py configure YOUR_KEY
    check             检查配置与依赖状态    python cli.py check

输出 JSON：{"success": bool, "markdown": str, "data": {...}}
"""

import json
import os
import sys
import importlib

SCRIPTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts")
sys.path.insert(0, SCRIPTS_DIR)


def _discover_capabilities() -> dict:
    """扫描 capabilities/*/cmd.py，自动注册命令"""
    commands = {}
    caps_dir = os.path.join(SCRIPTS_DIR, "capabilities")

    if not os.path.isdir(caps_dir):
        return commands

    for name in sorted(os.listdir(caps_dir)):
        cmd_path = os.path.join(caps_dir, name, "cmd.py")
        if not os.path.isfile(cmd_path):
            continue
        module_path = f"capabilities.{name}.cmd"
        try:
            mod = importlib.import_module(module_path)
            cmd_name = getattr(mod, 'COMMAND_NAME', name)
            commands[cmd_name] = module_path
        except Exception:
            pass

    return commands


def _usage(commands: dict):
    lines = ["**1688-xuanpin-sourcing 用法**\n", "```"]
    for name in sorted(commands):
        try:
            mod = importlib.import_module(commands[name])
            desc = getattr(mod, 'COMMAND_DESC', '')
            lines.append(f"python cli.py {name:<18} {desc}")
        except Exception:
            lines.append(f"python cli.py {name}")
    lines.append("```")

    print(json.dumps({
        "success": False,
        "data": {},
        "markdown": "\n".join(lines),
    }, ensure_ascii=False, indent=2))


def main():
    commands = _discover_capabilities()

    if len(sys.argv) < 2 or sys.argv[1] not in commands:
        _usage(commands)
        sys.exit(1)

    cmd = sys.argv[1]
    module_path = commands[cmd]

    sys.argv = [f"cli.py {cmd}"] + sys.argv[2:]

    module = importlib.import_module(module_path)
    module.main()


if __name__ == "__main__":
    main()
