"""SwiftHook 性能分析与报告模块

记录每个 hook 的执行时间，提供累计统计、最慢 hooks 排名等功能。
数据持久化到 ~/.swifthook/stats.json。
"""

import json
import os
import time
from collections import defaultdict
from dataclasses import dataclass, field, asdict
from typing import Any, Optional

from rich.console import Console
from rich.table import Table

from .models import HookResult, HookStatus
from .utils import ensure_directory, get_swifthook_dir

console = Console()


@dataclass
class HookStats:
    """单个 hook 的累计统计数据。"""
    hook_id: str
    hook_name: str = ""
    total_runs: int = 0
    total_passes: int = 0
    total_failures: int = 0
    total_errors: int = 0
    total_time: float = 0.0
    min_time: float = float("inf")
    max_time: float = 0.0
    last_run_time: float = 0.0

    @property
    def avg_time(self) -> float:
        """平均执行时间。"""
        if self.total_runs == 0:
            return 0.0
        return self.total_time / self.total_runs

    @property
    def pass_rate(self) -> float:
        """通过率。"""
        if self.total_runs == 0:
            return 0.0
        return self.total_passes / self.total_runs


@dataclass
class PerformanceData:
    """整体性能数据。"""
    hooks: dict[str, dict[str, Any]] = field(default_factory=dict)
    total_runs: int = 0
    total_time: float = 0.0


class PerformanceTracker:
    """性能追踪器。

    记录每次 hook 执行的性能数据，支持持久化存储和统计分析。
    """

    def __init__(self, stats_dir: Optional[str] = None) -> None:
        """初始化性能追踪器。

        Args:
            stats_dir: 统计数据存储目录（默认为 ~/.swifthook）
        """
        if stats_dir is None:
            stats_dir = get_swifthook_dir()

        self.stats_dir = ensure_directory(stats_dir)
        self.stats_file = os.path.join(self.stats_dir, "stats.json")
        self._data = self._load_data()

    def _load_data(self) -> PerformanceData:
        """从文件加载性能数据。

        Returns:
            PerformanceData 对象
        """
        if not os.path.isfile(self.stats_file):
            return PerformanceData()

        try:
            with open(self.stats_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return PerformanceData(
                hooks=data.get("hooks", {}),
                total_runs=data.get("total_runs", 0),
                total_time=data.get("total_time", 0.0),
            )
        except (json.JSONDecodeError, OSError):
            return PerformanceData()

    def _save_data(self) -> None:
        """将性能数据保存到文件。"""
        try:
            with open(self.stats_file, "w", encoding="utf-8") as f:
                json.dump(asdict(self._data), f, indent=2, ensure_ascii=False)
        except OSError as e:
            console.print(f"[yellow]警告: 保存性能数据失败: {e}[/yellow]")

    def record_hook_run(self, result: HookResult) -> None:
        """记录一次 hook 执行结果。

        Args:
            result: hook 执行结果
        """
        hook_id = result.hook_id

        # 获取或创建 hook 统计数据
        if hook_id not in self._data.hooks:
            self._data.hooks[hook_id] = {
                "hook_id": hook_id,
                "hook_name": result.hook_name,
                "total_runs": 0,
                "total_passes": 0,
                "total_failures": 0,
                "total_errors": 0,
                "total_time": 0.0,
                "min_time": float("inf"),
                "max_time": 0.0,
                "last_run_time": 0.0,
            }

        stats = self._data.hooks[hook_id]
        stats["total_runs"] += 1
        stats["total_time"] += result.duration
        stats["last_run_time"] = result.duration

        # 更新最小/最大时间
        if result.duration < stats["min_time"]:
            stats["min_time"] = result.duration
        if result.duration > stats["max_time"]:
            stats["max_time"] = result.duration

        # 更新状态计数
        if result.status == HookStatus.PASSED:
            stats["total_passes"] += 1
        elif result.status == HookStatus.FAILED:
            stats["total_failures"] += 1
        else:
            stats["total_errors"] += 1

        # 更新全局统计
        self._data.total_runs += 1
        self._data.total_time += result.duration

        # 保存数据
        self._save_data()

    def get_hook_stats(self, hook_id: str) -> Optional[HookStats]:
        """获取指定 hook 的统计数据。

        Args:
            hook_id: hook ID

        Returns:
            HookStats 对象，未找到则返回 None
        """
        if hook_id not in self._data.hooks:
            return None

        data = self._data.hooks[hook_id]
        return HookStats(
            hook_id=data["hook_id"],
            hook_name=data.get("hook_name", ""),
            total_runs=data.get("total_runs", 0),
            total_passes=data.get("total_passes", 0),
            total_failures=data.get("total_failures", 0),
            total_errors=data.get("total_errors", 0),
            total_time=data.get("total_time", 0.0),
            min_time=data.get("min_time", 0.0),
            max_time=data.get("max_time", 0.0),
            last_run_time=data.get("last_run_time", 0.0),
        )

    def get_all_stats(self) -> list[HookStats]:
        """获取所有 hook 的统计数据。

        Returns:
            HookStats 列表，按总运行时间降序排列
        """
        all_stats: list[HookStats] = []
        for hook_id in self._data.hooks:
            stats = self.get_hook_stats(hook_id)
            if stats is not None:
                all_stats.append(stats)

        # 按总运行时间降序排列
        all_stats.sort(key=lambda s: s.total_time, reverse=True)
        return all_stats

    def get_slowest_hooks(self, limit: int = 10) -> list[HookStats]:
        """获取最慢的 hooks 列表。

        Args:
            limit: 返回数量限制

        Returns:
            按平均执行时间降序排列的 HookStats 列表
        """
        all_stats = self.get_all_stats()
        # 过滤掉没有运行记录的
        active_stats = [s for s in all_stats if s.total_runs > 0]
        active_stats.sort(key=lambda s: s.avg_time, reverse=True)
        return active_stats[:limit]

    def reset_stats(self) -> None:
        """重置所有统计数据。"""
        self._data = PerformanceData()
        self._save_data()
        console.print("[green]性能统计数据已重置。[/green]")


def display_stats(tracker: PerformanceTracker) -> None:
    """以表格形式展示性能统计数据。

    Args:
        tracker: 性能追踪器
    """
    all_stats = tracker.get_all_stats()

    if not all_stats:
        console.print("[yellow]暂无性能统计数据。运行 hooks 后数据将自动收集。[/yellow]")
        return

    # 全局统计
    console.print("\n[bold]全局统计[/bold]")
    console.print(f"  总运行次数: {tracker._data.total_runs}")
    console.print(f"  总耗时: {tracker._data.total_time:.2f}s")
    if tracker._data.total_runs > 0:
        avg = tracker._data.total_time / tracker._data.total_runs
        console.print(f"  平均耗时: {avg:.2f}s/次")

    # Hook 详细统计表
    console.print(f"\n[bold]Hook 执行统计（共 {len(all_stats)} 个 hooks）[/bold]\n")

    table = Table(
        show_header=True,
        header_style="bold magenta",
        padding=(0, 2),
    )
    table.add_column("Hook", style="cyan", min_width=22)
    table.add_column("运行次数", justify="right", min_width=10)
    table.add_column("通过率", justify="right", min_width=10)
    table.add_column("平均时间", justify="right", min_width=10)
    table.add_column("最小时间", justify="right", min_width=10)
    table.add_column("最大时间", justify="right", min_width=10)
    table.add_column("总耗时", justify="right", min_width=10)

    for stats in all_stats:
        pass_rate_str = f"{stats.pass_rate:.1%}"
        # 通过率颜色
        if stats.pass_rate >= 0.9:
            pass_rate_style = "green"
        elif stats.pass_rate >= 0.7:
            pass_rate_style = "yellow"
        else:
            pass_rate_style = "red"

        min_time_str = f"{stats.min_time:.3f}s" if stats.min_time != float("inf") else "N/A"

        table.add_row(
            stats.hook_name or stats.hook_id,
            str(stats.total_runs),
            f"[{pass_rate_style}]{pass_rate_str}[/{pass_rate_style}]",
            f"{stats.avg_time:.3f}s",
            min_time_str,
            f"{stats.max_time:.3f}s",
            f"{stats.total_time:.2f}s",
        )

    console.print(table)

    # 最慢 hooks 排名
    slowest = tracker.get_slowest_hooks(5)
    if slowest:
        console.print(f"\n[bold yellow]最慢 Hooks TOP 5[/bold yellow]\n")
        slow_table = Table(
            show_header=True,
            header_style="bold yellow",
            padding=(0, 2),
        )
        slow_table.add_column("排名", justify="right", min_width=6)
        slow_table.add_column("Hook", style="cyan", min_width=22)
        slow_table.add_column("平均时间", justify="right", min_width=12)
        slow_table.add_column("总耗时", justify="right", min_width=12)

        for i, stats in enumerate(slowest, 1):
            slow_table.add_row(
                f"#{i}",
                stats.hook_name or stats.hook_id,
                f"{stats.avg_time:.3f}s",
                f"{stats.total_time:.2f}s",
            )

        console.print(slow_table)

    console.print(f"\n[dim]数据存储位置: {tracker.stats_file}[/dim]")
