"""SwiftHook TUI 仪表盘模块

使用 Rich 的 Layout、Panel、Table 组件构建终端仪表盘，
显示项目信息、hooks 列表、最近执行结果、性能统计。
"""

import os
from typing import Optional

from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

from .config import load_config, PreCommitConfig, ConfigError
from .git import (
    find_git_root,
    is_git_repo,
    detect_project_languages,
    get_staged_files,
    NotInGitRepoError,
)
from .installer import check_installation
from .performance import PerformanceTracker, display_stats

console = Console()


def build_dashboard(config_path: Optional[str] = None) -> Layout:
    """构建 TUI 仪表盘布局。

    Args:
        config_path: 配置文件路径

    Returns:
        Rich Layout 对象
    """
    layout = Layout()

    # 构建各个面板内容
    header = _build_header()
    project_panel = _build_project_panel()
    hooks_panel = _build_hooks_panel(config_path)
    status_panel = _build_status_panel()

    # 组合布局
    layout.split(
        Layout(name="header", size=3),
        Layout(name="body"),
    )
    layout["body"].split_row(
        Layout(name="left"),
        Layout(name="right"),
    )
    layout["left"].split(
        Layout(project_panel, name="project", ratio=2),
        Layout(hooks_panel, name="hooks", ratio=3),
    )
    layout["right"].split(
        Layout(status_panel, name="status", ratio=1),
    )

    layout["header"].update(header)
    return layout


def show_dashboard(config_path: Optional[str] = None) -> None:
    """显示 TUI 仪表盘。

    Args:
        config_path: 配置文件路径
    """
    console.clear()
    layout = build_dashboard(config_path)
    console.print(layout)

    # 显示性能统计
    try:
        tracker = PerformanceTracker()
        all_stats = tracker.get_all_stats()
        if all_stats:
            console.print()
            display_stats(tracker)
    except Exception:
        pass

    console.print("\n[dim]按 Ctrl+C 退出[/dim]")


def _build_header() -> Panel:
    """构建仪表盘头部面板。

    Returns:
        Rich Panel 对象
    """
    title_text = Text()
    title_text.append("SwiftHook", style="bold cyan")
    title_text.append(" Dashboard", style="bold white")
    title_text.append("  ", style="default")
    title_text.append("v1.0.0", style="dim")

    return Panel(
        title_text,
        style="blue",
        box=box.HEAVY,
    )


def _build_project_panel() -> Panel:
    """构建项目信息面板。

    Returns:
        Rich Panel 对象
    """
    table = Table(
        title="项目信息",
        show_header=False,
        box=box.SIMPLE,
        padding=(0, 1),
    )
    table.add_column("属性", style="bold cyan", min_width=15)
    table.add_column("值", min_width=30)

    if is_git_repo():
        try:
            git_root = find_git_root()
            project_name = os.path.basename(git_root)

            # 获取暂存区文件数
            try:
                staged = get_staged_files(git_root)
                staged_info = f"{len(staged)} 个文件"
            except Exception:
                staged_info = "获取失败"

            # 检测语言
            try:
                languages = detect_project_languages(git_root)
                if languages:
                    lang_str = ", ".join(
                        f"{lang} ({ratio:.0%})"
                        for lang, ratio in list(languages.items())[:5]
                    )
                else:
                    lang_str = "未检测到"
            except Exception:
                lang_str = "检测失败"

            table.add_row("项目名称", project_name)
            table.add_row("项目路径", git_root)
            table.add_row("暂存区文件", staged_info)
            table.add_row("项目语言", lang_str)

        except NotInGitRepoError:
            table.add_row("状态", "[red]不在 Git 仓库中[/red]")
    else:
        table.add_row("状态", "[red]不在 Git 仓库中[/red]")

    return Panel(table, title="[bold]项目信息[/bold]", border_style="green")


def _build_hooks_panel(config_path: Optional[str] = None) -> Panel:
    """构建 Hooks 列表面板。

    Args:
        config_path: 配置文件路径

    Returns:
        Rich Panel 对象
    """
    table = Table(
        title="已配置 Hooks",
        show_header=True,
        header_style="bold magenta",
        box=box.SIMPLE,
        padding=(0, 1),
    )
    table.add_column("ID", style="cyan", min_width=22)
    table.add_column("名称", min_width=18)
    table.add_column("语言", min_width=10)
    table.add_column("文件过滤", style="dim", min_width=15)

    try:
        config = load_config(config_path)
        for repo in config.repos:
            for hook in repo.hooks:
                files_filter = hook.files or "所有文件"
                table.add_row(
                    hook.id,
                    hook.name,
                    hook.language,
                    files_filter,
                )
    except ConfigError as e:
        table.add_row("[red]配置错误[/red]", str(e), "", "")

    if table.row_count == 0:
        table.add_row("[dim]无[/dim]", "[dim]运行 swifthook init 初始化[/dim]", "", "")

    return Panel(table, title="[bold]Hooks 列表[/bold]", border_style="cyan")


def _build_status_panel() -> Panel:
    """构建状态面板。

    Returns:
        Rich Panel 对象
    """
    table = Table(
        title="系统状态",
        show_header=False,
        box=box.SIMPLE,
        padding=(0, 1),
    )
    table.add_column("项目", style="bold cyan", min_width=15)
    table.add_column("状态", min_width=20)

    # 检查安装状态
    installed = check_installation()
    if installed:
        table.add_row("Hooks 安装", "[green]已安装[/green]")
    else:
        table.add_row("Hooks 安装", "[red]未安装[/red]")

    # 检查配置文件
    try:
        config = load_config()
        hook_count = sum(len(r.hooks) for r in config.repos)
        table.add_row("配置文件", f"[green]有效[/green] ({hook_count} 个 hooks)")
    except ConfigError:
        table.add_row("配置文件", "[red]未找到或无效[/red]")

    # 检查性能数据
    try:
        tracker = PerformanceTracker()
        total_runs = tracker._data.total_runs
        if total_runs > 0:
            table.add_row("性能数据", f"[green]{total_runs} 次运行记录[/green]")
        else:
            table.add_row("性能数据", "[dim]暂无数据[/dim]")
    except Exception:
        table.add_row("性能数据", "[dim]不可用[/dim]")

    # 快速命令提示
    table.add_row("", "")
    table.add_row("[bold]快速命令[/bold]", "")
    table.add_row("  swifthook init", "初始化配置")
    table.add_row("  swifthook install", "安装 hooks")
    table.add_row("  swifthook run", "运行 hooks")
    table.add_row("  swifthook recommend", "AI 推荐")
    table.add_row("  swifthook stats", "性能统计")
    table.add_row("  swifthook check", "检查配置")

    return Panel(table, title="[bold]系统状态[/bold]", border_style="yellow")
