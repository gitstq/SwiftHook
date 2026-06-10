"""SwiftHook CLI 入口模块

使用 Click 框架提供所有命令定义，是 SwiftHook 的主入口点。
"""

import os
import sys
from typing import Optional

import click
from rich.console import Console

from swift_hook import __version__

console = Console()


@click.group()
@click.version_option(version=__version__, prog_name="swifthook")
def main() -> None:
    """SwiftHook — 轻量级终端 Git Hooks 智能管理引擎

    兼容 .pre-commit-config.yaml 格式，提供并行执行、AI 推荐、性能分析等功能。
    """
    pass


@main.command()
@click.option(
    "--config", "-c",
    default=None,
    help="指定配置文件路径",
)
def init(config: Optional[str]) -> None:
    """初始化配置文件（生成 .pre-commit-config.yaml 模板）。"""
    from .config import generate_default_config, get_config_path, resolve_path
    from .utils import ensure_directory

    config_path = config or get_config_path()
    abs_path = resolve_path(config_path)

    if abs_path and _file_exists(abs_path):
        if not click.confirm(f"配置文件 {abs_path} 已存在，是否覆盖？"):
            console.print("[yellow]已取消。[/yellow]")
            return

    try:
        content = generate_default_config()
        dir_name = os.path.dirname(abs_path)
        if dir_name:
            ensure_directory(dir_name)
        with open(abs_path, "w", encoding="utf-8") as f:
            f.write(content)
        console.print(f"[green]配置文件已生成: {abs_path}[/green]")
        console.print("[dim]请根据项目需求修改配置，然后运行 'swifthook install' 安装 hooks。[/dim]")
    except OSError as e:
        console.print(f"[red]生成配置文件失败: {e}[/red]")
        sys.exit(1)


@main.command()
@click.option(
    "--config", "-c",
    default=None,
    help="指定配置文件路径",
)
def install(config: Optional[str]) -> None:
    """安装 Git hooks（创建 .git/hooks/pre-commit）。"""
    from .installer import install_hooks

    success = install_hooks(config)
    if not success:
        sys.exit(1)


@main.command()
def uninstall() -> None:
    """卸载 Git hooks。"""
    from .installer import uninstall_hooks

    success = uninstall_hooks()
    if not success:
        sys.exit(1)


@main.command()
@click.argument("hooks", nargs=-1, required=False)
@click.option(
    "--all-files", is_flag=True,
    default=False,
    help="对所有文件运行（不只是暂存区）",
)
@click.option(
    "--staged-only", is_flag=True,
    default=False,
    hidden=True,
    help="只对暂存区文件运行（内部使用）",
)
@click.option(
    "--config", "-c",
    default=None,
    help="指定配置文件路径",
)
@click.option(
    "--timeout", "-t",
    default=300,
    type=int,
    help="单个 hook 超时时间（秒）",
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    default=False,
    help="显示详细输出",
)
def run(
    hooks: tuple[str, ...],
    all_files: bool,
    staged_only: bool,
    config: Optional[str],
    timeout: int,
    verbose: bool,
) -> None:
    """运行 hooks（支持指定特定 hooks，默认运行全部）。"""
    from .config import load_config, ConfigError
    from .runner import HookRunner, format_run_result
    from .performance import PerformanceTracker

    # 加载配置
    try:
        config_obj = load_config(config)
    except ConfigError as e:
        console.print(f"[red]配置错误: {e}[/red]")
        sys.exit(1)

    if not config_obj.repos:
        console.print("[yellow]配置文件中没有定义任何 hooks。[/yellow]")
        sys.exit(0)

    # 初始化性能追踪器
    perf_tracker = PerformanceTracker()

    # 创建执行引擎
    hook_ids = list(hooks) if hooks else None
    runner = HookRunner(
        config=config_obj,
        timeout=timeout,
        perf_tracker=perf_tracker,
    )

    # 执行 hooks
    console.print("[bold]SwiftHook 开始运行...[/bold]\n")
    result = runner.run(
        hook_ids=hook_ids,
        all_files=all_files,
        staged_only=not all_files,
    )

    # 输出结果
    if result.results:
        format_run_result(result)

    # 根据结果设置退出码
    if not result.success:
        sys.exit(1)


@main.command()
@click.option(
    "--project-path", "-p",
    default=None,
    help="指定项目路径",
)
def recommend(project_path: Optional[str]) -> None:
    """AI 推荐适合当前项目的 hooks。"""
    from .ai_recommender import recommend_hooks, display_recommendations

    console.print("[bold cyan]SwiftHook AI Hooks 推荐[/bold cyan]")
    console.print("[dim]基于项目语言分析，为你推荐最适合的 hooks[/dim]\n")

    recommendations = recommend_hooks(project_path)
    display_recommendations(recommendations)


# marketplace 命令组
@main.group(name="marketplace")
def marketplace_group() -> None:
    """社区 hooks 市场操作。"""
    pass


@marketplace_group.command(name="list")
@click.option(
    "--category",
    type=click.Choice(["format", "lint", "security", "performance"]),
    default=None,
    help="按类别过滤",
)
@click.option(
    "--details",
    is_flag=True,
    default=False,
    help="显示详细信息",
)
def mp_list(category: Optional[str], details: bool) -> None:
    """浏览市场 hooks 列表。"""
    from .marketplace import browse_marketplace, display_marketplace

    hooks = browse_marketplace(category=category)
    display_marketplace(hooks, show_details=details)


@marketplace_group.command(name="install")
@click.argument("hook_name")
def mp_install(hook_name: str) -> None:
    """安装市场 hook 到配置文件。"""
    from .marketplace import install_from_marketplace

    success = install_from_marketplace(hook_name)
    if not success:
        sys.exit(1)


@marketplace_group.command(name="search")
@click.argument("query")
def mp_search(query: str) -> None:
    """搜索市场 hooks。"""
    from .marketplace import browse_marketplace, display_marketplace

    hooks = browse_marketplace(search=query)
    display_marketplace(hooks, show_details=True)


@main.command()
@click.option(
    "--reset",
    is_flag=True,
    default=False,
    help="重置统计数据",
)
def stats(reset: bool) -> None:
    """显示 hooks 执行性能统计。"""
    from .performance import PerformanceTracker, display_stats

    tracker = PerformanceTracker()

    if reset:
        if click.confirm("确定要重置所有性能统计数据？"):
            tracker.reset_stats()
        return

    display_stats(tracker)


@main.command()
@click.option(
    "--config", "-c",
    default=None,
    help="指定配置文件路径",
)
def check(config: Optional[str]) -> None:
    """检查配置文件有效性。"""
    from .config import load_config, validate_config, ConfigError

    try:
        config_obj = load_config(config)
    except ConfigError as e:
        console.print(f"[red]配置文件错误: {e}[/red]")
        sys.exit(1)

    errors = validate_config(config_obj)

    if errors:
        console.print(f"[red]配置文件存在 {len(errors)} 个问题:[/red]\n")
        for i, error in enumerate(errors, 1):
            console.print(f"  [red]{i}. {error}[/red]")
        sys.exit(1)
    else:
        hook_count = sum(len(r.hooks) for r in config_obj.repos)
        repo_count = len(config_obj.repos)
        console.print(f"[green]配置文件有效！[/green]")
        console.print(f"  配置文件: {config_obj.config_file}")
        console.print(f"  Repo 数量: {repo_count}")
        console.print(f"  Hook 数量: {hook_count}")


@main.command(name="version")
def version_cmd() -> None:
    """显示版本号。"""
    console.print(f"SwiftHook v{__version__}")


@main.command()
@click.option(
    "--config", "-c",
    default=None,
    help="指定配置文件路径",
)
def dashboard(config: Optional[str]) -> None:
    """显示 TUI 仪表盘。"""
    from .tui import show_dashboard

    show_dashboard(config)


# 辅助函数
def _file_exists(path: str) -> bool:
    """检查文件是否存在。

    Args:
        path: 文件路径

    Returns:
        文件是否存在
    """
    return os.path.isfile(path)


# 入口点
if __name__ == "__main__":
    main()
