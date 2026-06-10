#!/usr/bin/env python3
"""SwiftHook 示例 Hook: 检查 JSON 语法

检查 JSON 文件的语法有效性。
用法: python check_json.py <file1> <file2> ...
"""

import json
import sys
from typing import Optional


def check_json_file(file_path: str) -> Optional[str]:
    """检查 JSON 文件语法。

    Args:
        file_path: 待检查的 JSON 文件路径

    Returns:
        错误信息字符串，None 表示通过
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            json.load(f)
        return None
    except json.JSONDecodeError as e:
        return f"第 {e.lineno} 行, 第 {e.colno} 列: {e.msg}"
    except OSError as e:
        return f"无法读取文件: {e}"


def main() -> int:
    """主函数。

    Returns:
        0 表示通过，1 表示发现问题
    """
    if len(sys.argv) < 2:
        print("用法: check_json.py <file1> [file2] ...", file=sys.stderr)
        return 1

    total_errors = 0

    for file_path in sys.argv[1:]:
        error = check_json_file(file_path)
        if error:
            total_errors += 1
            print(f"{file_path}: JSON 语法错误")
            print(f"  {error}")

    if total_errors > 0:
        print(f"\n发现 {total_errors} 个 JSON 文件有语法问题。")
        return 1
    else:
        return 0


if __name__ == "__main__":
    sys.exit(main())
