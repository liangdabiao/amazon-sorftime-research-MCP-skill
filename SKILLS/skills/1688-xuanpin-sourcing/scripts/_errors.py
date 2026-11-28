#!/usr/bin/env python3
"""统一错误类型"""


class ServiceError(Exception):
    """业务服务错误——message 为用户可读中文描述"""

    def __init__(self, message: str, retryable: bool = False):
        super().__init__(message)
        self.message = message
        self.retryable = retryable
