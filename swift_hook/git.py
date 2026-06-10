"""SwiftHook Git 操作模块

提供 Git 仓库检测、暂存区文件获取、项目语言分析、hooks 安装/卸载等功能。
"""

import os
import subprocess
from collections import Counter
from pathlib import Path
from typing import Optional

from .utils import run_command, resolve_path


class GitError(Exception):
    """Git 操作异常。"""
    pass


class NotInGitRepoError(GitError):
    """不在 Git 仓库中的异常。"""
    pass


def find_git_root(start_path: Optional[str] = None) -> str:
    """查找 Git 仓库根目录。

    从指定路径（或当前目录）开始向上查找 .git 目录。

    Args:
        start_path: 搜索起始路径

    Returns:
        Git 仓库根目录的绝对路径

    Raises:
        NotInGitRepoError: 不在 Git 仓库中
    """
    if start_path is None:
        start_path = os.getcwd()

    current = os.path.abspath(start_path)
    while True:
        git_dir = os.path.join(current, ".git")
        if os.path.isdir(git_dir):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            raise NotInGitRepoError(
                f"不在 Git 仓库中: {start_path}"
            )
        current = parent


def is_git_repo(path: Optional[str] = None) -> bool:
    """检查指定路径是否在 Git 仓库中。

    Args:
        path: 待检查的路径

    Returns:
        是否在 Git 仓库中
    """
    try:
        find_git_root(path)
        return True
    except NotInGitRepoError:
        return False


def get_staged_files(git_root: Optional[str] = None) -> list[str]:
    """获取 Git 暂存区中的文件列表。

    Args:
        git_root: Git 仓库根目录

    Returns:
        暂存区文件路径列表（相对于仓库根目录）

    Raises:
        GitError: Git 命令执行失败
    """
    if git_root is None:
        git_root = find_git_root()

    try:
        result = run_command(
            ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
            cwd=git_root,
        )
        if result.returncode != 0:
            raise GitError(f"获取暂存区文件失败: {result.stderr.strip()}")
        files = [f for f in result.stdout.strip().split("\n") if f]
        return files
    except subprocess.TimeoutExpired:
        raise GitError("获取暂存区文件超时")


def get_all_tracked_files(git_root: Optional[str] = None) -> list[str]:
    """获取 Git 仓库中所有跟踪的文件列表。

    Args:
        git_root: Git 仓库根目录

    Returns:
        所有跟踪文件路径列表（相对于仓库根目录）

    Raises:
        GitError: Git 命令执行失败
    """
    if git_root is None:
        git_root = find_git_root()

    try:
        result = run_command(
            ["git", "ls-files"],
            cwd=git_root,
        )
        if result.returncode != 0:
            raise GitError(f"获取跟踪文件失败: {result.stderr.strip()}")
        files = [f for f in result.stdout.strip().split("\n") if f]
        return files
    except subprocess.TimeoutExpired:
        raise GitError("获取跟踪文件超时")


def detect_project_languages(git_root: Optional[str] = None) -> dict[str, float]:
    """通过文件扩展名统计检测项目使用的编程语言。

    Args:
        git_root: Git 仓库根目录

    Returns:
        语言及其占比的字典，如 {"Python": 0.6, "YAML": 0.3, "Markdown": 0.1}
    """
    if git_root is None:
        git_root = find_git_root()

    # 扩展名到语言的映射
    extension_map: dict[str, str] = {
        ".py": "Python",
        ".pyi": "Python",
        ".js": "JavaScript",
        ".jsx": "JavaScript",
        ".ts": "TypeScript",
        ".tsx": "TypeScript",
        ".mjs": "JavaScript",
        ".cjs": "JavaScript",
        ".go": "Go",
        ".rs": "Rust",
        ".java": "Java",
        ".kt": "Kotlin",
        ".scala": "Scala",
        ".rb": "Ruby",
        ".php": "PHP",
        ".swift": "Swift",
        ".c": "C",
        ".cpp": "C++",
        ".cc": "C++",
        ".cxx": "C++",
        ".h": "C/C++ Header",
        ".hpp": "C++ Header",
        ".cs": "C#",
        ".r": "R",
        ".R": "R",
        ".lua": "Lua",
        ".sh": "Shell",
        ".bash": "Shell",
        ".zsh": "Shell",
        ".ps1": "PowerShell",
        ".sql": "SQL",
        ".html": "HTML",
        ".htm": "HTML",
        ".css": "CSS",
        ".scss": "SCSS",
        ".sass": "SCSS",
        ".less": "Less",
        ".vue": "Vue",
        ".svelte": "Svelte",
        ".yaml": "YAML",
        ".yml": "YAML",
        ".json": "JSON",
        ".toml": "TOML",
        ".xml": "XML",
        ".md": "Markdown",
        ".rst": "reStructuredText",
        ".txt": "Text",
        ".cfg": "Config",
        ".ini": "Config",
        ".dockerfile": "Dockerfile",
    }

    # Dockerfile 特殊处理
    dockerfile_names = {"Dockerfile", "dockerfile", "Dockerfile.dev", "Dockerfile.prod"}

    files = get_all_tracked_files(git_root)
    if not files:
        return {}

    counter: Counter[str] = Counter()
    for file_path in files:
        basename = os.path.basename(file_path)
        if basename in dockerfile_names:
            counter["Dockerfile"] += 1
            continue
        _, ext = os.path.splitext(file_path)
        if ext in extension_map:
            counter[extension_map[ext]] += 1

    total = sum(counter.values())
    if total == 0:
        return {}

    return {lang: count / total for lang, count in counter.most_common()}


def install_hook_script(git_root: Optional[str] = None) -> str:
    """安装 Git pre-commit hook 脚本。

    Args:
        git_root: Git 仓库根目录

    Returns:
        hook 脚本文件路径

    Raises:
        GitError: 安装失败
    """
    if git_root is None:
        git_root = find_git_root()

    hooks_dir = os.path.join(git_root, ".git", "hooks")
    hook_path = os.path.join(hooks_dir, "pre-commit")

    # 确保 hooks 目录存在
    os.makedirs(hooks_dir, exist_ok=True)

    # hook 脚本内容
    hook_content = """#!/bin/sh
# SwiftHook pre-commit hook
# 由 SwiftHook 自动生成，请勿手动修改

# 获取 swifthook 可执行文件路径
SWIFTHOOK_CMD="swifthook"

# 检查 swifthook 是否可用
if ! command -v "$SWIFTHOOK_CMD" >/dev/null 2>&1; then
    echo "[SwiftHook] 错误: 未找到 swifthook 命令，请确保已安装。"
    echo "[SwiftHook] 安装方法: pip install swift-hook"
    exit 1
fi

# 执行 swifthook run
exec "$SWIFTHOOK_CMD" run --staged-only
"""

    try:
        with open(hook_path, "w", encoding="utf-8") as f:
            f.write(hook_content)
        # 设置可执行权限
        os.chmod(hook_path, 0o755)
        return hook_path
    except OSError as e:
        raise GitError(f"安装 hook 脚本失败: {e}")


def uninstall_hook_script(git_root: Optional[str] = None) -> bool:
    """卸载 Git pre-commit hook 脚本。

    只删除由 SwiftHook 创建的 hook 脚本（通过检查文件头部标识）。

    Args:
        git_root: Git 仓库根目录

    Returns:
        是否成功删除

    Raises:
        GitError: 卸载失败
    """
    if git_root is None:
        git_root = find_git_root()

    hook_path = os.path.join(git_root, ".git", "hooks", "pre-commit")

    if not os.path.isfile(hook_path):
        return False

    try:
        with open(hook_path, "r", encoding="utf-8") as f:
            # 读取前几行来检查是否是 SwiftHook 创建的 hook
            header = f.read(200)
        # 检查是否是 SwiftHook 创建的 hook
        if "SwiftHook" not in header:
            return False
        os.remove(hook_path)
        return True
    except OSError as e:
        raise GitError(f"卸载 hook 脚本失败: {e}")
