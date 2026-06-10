#!/usr/bin/env python3
"""SwiftHook 示例 Hook: 检测行尾空白

检测文件中行尾的多余空白字符（空格和制表符）。
用法: python trailing_whitespace.py <file1> <file2> ...
"""

import sys
from typing import Optional


def check_trailing_whitespace(file_path: str) -> list[tuple[int, str]]:
    """检查文件中的行尾空白。

    Args:
        file_path: 待检查的文件路径

    Returns:
        包含 (行号, 行内容) 的列表，每项代表一个有行尾空白的行
    """
    issues: list[tuple[int, str]] = []

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, start=1):
                # 去除换行符后检查行尾空白
                stripped = line.rstrip("\n\r")
                if stripped != stripped.rstrip():
                    issues.append((line_num, stripped))
    except (OSError, UnicodeDecodeError) as e:
        print(f"警告: 无法读取文件 {file_path}: {e}", file=sys.stderr)
        return issues

    return issues


def main() -> int:
    """主函数。

    Returns:
        0 表示通过，1 表示发现问题
    """
    if len(sys.argv) < 2:
        print("用法: trailing_whitespace.py <file1> [file2] ...", file=sys.stderr)
        return 1

    total_issues = 0

    for file_path in sys.argv[1:]:
        issues = check_trailing_whitespace(file_path)
        if issues:
            total_issues += len(issues)
            print(f"\n{file_path}:")
            for line_num, line in issues:
                # 显示问题行，高亮行尾空白
                print(f"  {line_num}: {line.rstrip()}[行尾空白]")

    if total_issues > 0:
        print(f"\n发现 {total_issues} 处行尾空白问题。")
        return 1
    else:
        return 0


if __name__ == "__main__":
    sys.exit(main())
