"""SwiftHook 工具函数模块

提供文件匹配、正则匹配、版本检查、路径处理等通用工具函数。
"""

import fnmatch
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Optional


def match_glob(file_path: str, pattern: str) -> bool:
    """使用 glob 模式匹配文件路径。

    Args:
        file_path: 待匹配的文件路径
        pattern: glob 模式字符串（如 *.py, **/*.yaml）

    Returns:
        是否匹配成功
    """
    return fnmatch.fnmatch(file_path, pattern)


def match_regex(file_path: str, pattern: str) -> bool:
    """使用正则表达式匹配文件路径。

    Args:
        file_path: 待匹配的文件路径
        pattern: 正则表达式字符串

    Returns:
        是否匹配成功
    """
    try:
        return bool(re.search(pattern, file_path))
    except re.error:
        return False


def match_file_patterns(file_path: str, files: Optional[list[str]] = None,
                        exclude: Optional[list[str]] = None) -> bool:
    """综合匹配文件路径，支持 files（白名单）和 exclude（黑名单）。

    如果指定了 files，则文件必须匹配其中至少一个模式。
    如果指定了 exclude，则文件不能匹配其中任何一个模式。

    Args:
        file_path: 待匹配的文件路径
        files: 包含的文件模式列表（glob 或正则）
        exclude: 排除的文件模式列表（glob 或正则）

    Returns:
        文件是否通过过滤
    """
    # 如果有 files 白名单，文件必须匹配其中之一
    if files:
        matched = False
        for pattern in files:
            if match_glob(file_path, pattern) or match_regex(file_path, pattern):
                matched = True
                break
        if not matched:
            return False

    # 如果有 exclude 黑名单，文件不能匹配其中任何一个
    if exclude:
        for pattern in exclude:
            if match_glob(file_path, pattern) or match_regex(file_path, pattern):
                return False

    return True


def get_python_version() -> tuple[int, int, int]:
    """获取当前 Python 版本号。

    Returns:
        版本号元组 (major, minor, micro)
    """
    return (sys.version_info.major, sys.version_info.minor, sys.version_info.micro)


def check_python_version(min_version: tuple[int, int] = (3, 10)) -> bool:
    """检查 Python 版本是否满足最低要求。

    Args:
        min_version: 最低版本号元组 (major, minor)

    Returns:
        是否满足要求
    """
    current = get_python_version()
    return (current[0], current[1]) >= min_version


def resolve_path(path: str, base_dir: Optional[str] = None) -> str:
    """解析文件路径，支持相对路径和绝对路径。

    Args:
        path: 待解析的路径
        base_dir: 基础目录（默认为当前工作目录）

    Returns:
        解析后的绝对路径
    """
    if base_dir is None:
        base_dir = os.getcwd()
    if os.path.isabs(path):
        return os.path.normpath(path)
    return os.path.normpath(os.path.join(base_dir, path))


def ensure_directory(path: str) -> str:
    """确保目录存在，不存在则创建。

    Args:
        path: 目录路径

    Returns:
        目录的绝对路径
    """
    abs_path = os.path.abspath(path)
    os.makedirs(abs_path, exist_ok=True)
    return abs_path


def run_command(cmd: list[str], cwd: Optional[str] = None,
                timeout: int = 300, check: bool = False) -> subprocess.CompletedProcess:
    """运行外部命令并返回结果。

    Args:
        cmd: 命令和参数列表
        cwd: 工作目录
        timeout: 超时时间（秒）
        check: 是否在非零退出码时抛出异常

    Returns:
        命令执行结果

    Raises:
        subprocess.TimeoutExpired: 命令超时
        subprocess.CalledProcessError: 命令返回非零退出码且 check=True
    """
    return subprocess.run(
        cmd,
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=check,
    )


def get_swifthook_dir() -> str:
    """获取 SwiftHook 数据目录路径。

    Returns:
        数据目录的绝对路径（~/.swifthook）
    """
    home = Path.home()
    return str(home / ".swifthook")


def get_config_path(project_root: Optional[str] = None) -> str:
    """获取 .pre-commit-config.yaml 配置文件路径。

    Args:
        project_root: 项目根目录（默认为当前目录）

    Returns:
        配置文件的绝对路径
    """
    if project_root is None:
        project_root = os.getcwd()
    return os.path.join(project_root, ".pre-commit-config.yaml")


def truncate_string(s: str, max_length: int = 80) -> str:
    """截断字符串，超出部分用省略号替代。

    Args:
        s: 原始字符串
        max_length: 最大长度

    Returns:
        截断后的字符串
    """
    if len(s) <= max_length:
        return s
    return s[: max_length - 3] + "..."
