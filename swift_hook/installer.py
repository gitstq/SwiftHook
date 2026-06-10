"""SwiftHook Hooks 安装管理模块

负责安装和卸载 Git hooks，管理 hook 脚本的生命周期。
"""

import os
from typing import Optional

from rich.console import Console

from .config import load_config, ConfigError
from .git import (
    find_git_root,
    is_git_repo,
    install_hook_script,
    uninstall_hook_script,
    NotInGitRepoError,
    GitError,
)

console = Console()


def install_hooks(config_path: Optional[str] = None) -> bool:
    """安装 Git hooks 到当前项目。

    会检查配置文件有效性，然后在 .git/hooks/ 目录下创建 pre-commit 脚本。

    Args:
        config_path: 配置文件路径

    Returns:
        是否安装成功
    """
    # 检查是否在 Git 仓库中
    if not is_git_repo():
        console.print("[red]错误: 当前目录不在 Git 仓库中。[/red]")
        return False

    try:
        git_root = find_git_root()
    except NotInGitRepoError as e:
        console.print(f"[red]错误: {e}[/red]")
        return False

    # 验证配置文件
    try:
        config = load_config(config_path)
    except ConfigError as e:
        console.print(f"[red]配置文件错误: {e}[/red]")
        return False

    if not config.repos:
        console.print("[yellow]警告: 配置文件中没有定义任何 hooks。[/yellow]")
        return False

    # 安装 hook 脚本
    try:
        hook_path = install_hook_script(git_root)
        console.print(f"[green]SwiftHook hooks 已安装成功！[/green]")
        console.print(f"  Hook 脚本: {hook_path}")
        console.print(f"  配置文件: {config.config_file}")
        console.print(f"  Hooks 数量: {sum(len(r.hooks) for r in config.repos)}")
        return True
    except GitError as e:
        console.print(f"[red]安装失败: {e}[/red]")
        return False


def uninstall_hooks(config_path: Optional[str] = None) -> bool:
    """从当前项目卸载 Git hooks。

    只会删除由 SwiftHook 创建的 hook 脚本。

    Args:
        config_path: 配置文件路径（未使用，保留接口一致性）

    Returns:
        是否成功卸载
    """
    # 检查是否在 Git 仓库中
    if not is_git_repo():
        console.print("[red]错误: 当前目录不在 Git 仓库中。[/red]")
        return False

    try:
        git_root = find_git_root()
    except NotInGitRepoError as e:
        console.print(f"[red]错误: {e}[/red]")
        return False

    try:
        removed = uninstall_hook_script(git_root)
        if removed:
            console.print("[green]SwiftHook hooks 已卸载成功。[/green]")
            return True
        else:
            console.print("[yellow]未找到 SwiftHook 安装的 hook 脚本。[/yellow]")
            return False
    except GitError as e:
        console.print(f"[red]卸载失败: {e}[/red]")
        return False


def check_installation() -> bool:
    """检查 SwiftHook hooks 是否已安装。

    Returns:
        是否已安装
    """
    if not is_git_repo():
        return False

    try:
        git_root = find_git_root()
        hook_path = os.path.join(git_root, ".git", "hooks", "pre-commit")
        if not os.path.isfile(hook_path):
            return False

        with open(hook_path, "r", encoding="utf-8") as f:
            content = f.read(200)
        return "SwiftHook" in content
    except (NotInGitRepoError, OSError):
        return False
