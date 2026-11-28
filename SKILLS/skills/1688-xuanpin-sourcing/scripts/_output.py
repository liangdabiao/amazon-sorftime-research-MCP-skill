#!/usr/bin/env python3
"""统一 JSON 输出（与 1688 技能家族约定一致）"""

import json
import sys


def make_output(success: bool, markdown: str, data: dict = None) -> dict:
    return {
        "success": bool(success),
        "markdown": markdown,
        "data": data if data is not None else {},
    }


def print_output(output: dict):
    print(json.dumps(output, ensure_ascii=False, indent=2))


def print_error(error: Exception, data: dict = None):
    """打印错误输出：ServiceError 用其 message，其他异常带堆栈类型名"""
    from _errors import ServiceError
    if isinstance(error, ServiceError):
        msg = error.message
        if error.retryable:
            msg += "\n\n（该错误可重试，建议稍后再试一次）"
    else:
        msg = f"❌ 执行异常：{type(error).__name__}: {error}"
    print_output(make_output(success=False, markdown=msg, data=data if data is not None else {}))
