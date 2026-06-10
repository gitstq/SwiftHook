#!/usr/bin/env python3
"""SwiftHook 示例 Hook: 检查 YAML 语法

检查 YAML 文件的语法有效性。
用法: python check_yaml.py <file1> <file2> ...
"""

import sys
from typing import Optional

try:
    import yaml
    from yaml import YAMLError
except ImportError:
    print("错误: 需要安装 PyYAML 库。运行: pip install pyyaml", file=sys.stderr)
    sys.exit(1)


def check_yaml_file(file_path: str) -> Optional[str]:
    """检查 YAML 文件语法。

    Args:
        file_path: 待检查的 YAML 文件路径

    Returns:
        错误信息字符串，None 表示通过
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            yaml.safe_load(f)
        return None
    except YAMLError as e:
        return str(e)
    except OSError as e:
        return f"无法读取文件: {e}"


def main() -> int:
    """主函数。

    Returns:
        0 表示通过，1 表示发现问题
    """
    if len(sys.argv) < 2:
        print("用法: check_yaml.py <file1> [file2] ...", file=sys.stderr)
        return 1

    total_errors = 0

    for file_path in sys.argv[1:]:
        error = check_yaml_file(file_path)
        if error:
            total_errors += 1
            print(f"{file_path}: YAML 语法错误")
            print(f"  {error}")

    if total_errors > 0:
        print(f"\n发现 {total_errors} 个 YAML 文件有语法问题。")
        return 1
    else:
        return 0


if __name__ == "__main__":
    sys.exit(main())
