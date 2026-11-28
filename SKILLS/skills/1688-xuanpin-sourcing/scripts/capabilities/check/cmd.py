#!/usr/bin/env python3
"""健康检查 CLI 入口"""

COMMAND_NAME = "check"
COMMAND_DESC = "检查密钥连通性与兄弟技能可用性"

import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..')))

from _output import make_output, print_output, print_error
from capabilities.check import service


def main():
    try:
        result = service.execute({})
        print_output(result)
    except Exception as error:
        print_error(error)


if __name__ == "__main__":
    main()
