"""SwiftHook Hooks 并行执行引擎

使用 ThreadPoolExecutor 并行执行 hooks，支持文件过滤、超时控制和结果收集。
"""

import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed, Future
from typing import TYPE_CHECKING, Optional

from rich.console import Console

from .config import HookConfig, PreCommitConfig, RepoConfig
from .git import find_git_root, get_staged_files, get_all_tracked_files
from .models import HookResult, HookStatus, RunResult
from .utils import match_file_patterns, run_command

if TYPE_CHECKING:
    from .performance import PerformanceTracker

console = Console()


class HookRunner:
    """Hooks 并行执行引擎。

    使用线程池并行执行多个 hooks，支持文件过滤、超时控制和结果格式化输出。
    """

    def __init__(
        self,
        config: PreCommitConfig,
        timeout: int = 300,
        max_workers: Optional[int] = None,
        perf_tracker: Optional["PerformanceTracker"] = None,
    ) -> None:
        """初始化执行引擎。

        Args:
            config: 已解析的配置对象
            timeout: 单个 hook 的超时时间（秒）
            max_workers: 最大并行线程数（默认根据 CPU 核心数自动确定）
            perf_tracker: 性能追踪器实例
        """
        self.config = config
        self.timeout = timeout
        self.max_workers = max_workers
        self.perf_tracker = perf_tracker

    def _filter_files(
        self,
        all_files: list[str],
        hook: HookConfig,
        global_files: Optional[str] = None,
        global_exclude: Optional[str] = None,
    ) -> list[str]:
        """根据 hook 配置过滤文件列表。

        Args:
            all_files: 所有待检查的文件列表
            hook: hook 配置
            global_files: 全局文件过滤模式
            global_exclude: 全局排除模式

        Returns:
        过滤后的文件列表
        """
        filtered: list[str] = []

        # 构建文件过滤列表
        files_patterns: list[str] = []
        if global_files:
            files_patterns.append(global_files)
        if hook.files:
            files_patterns.append(hook.files)

        # 构建排除列表
        exclude_patterns: list[str] = []
        if global_exclude:
            exclude_patterns.append(global_exclude)
        if hook.exclude:
            exclude_patterns.append(hook.exclude)

        for file_path in all_files:
            if match_file_patterns(
                file_path,
                files=files_patterns if files_patterns else None,
                exclude=exclude_patterns if exclude_patterns else None,
            ):
                filtered.append(file_path)

        return filtered

    def _execute_hook(
        self,
        hook: HookConfig,
        repo: RepoConfig,
        files: list[str],
        git_root: str,
    ) -> HookResult:
        """执行单个 hook。

        Args:
            hook: hook 配置
            repo: 所属 repo 配置
            files: 待检查的文件列表
            git_root: Git 仓库根目录

        Returns:
            HookResult 执行结果
        """
        start_time = time.monotonic()

        # 如果没有文件需要检查且不是 always_run，则跳过
        if not files and not hook.always_run:
            return HookResult(
                hook_id=hook.id,
                hook_name=hook.name,
                status=HookStatus.SKIPPED,
                duration=0.0,
                files_checked=0,
            )

        # 构建命令
        cmd_parts = hook.entry.split()

        # 添加参数
        cmd_parts.extend(hook.args)

        # 如果 pass_filenames，将文件路径添加到命令末尾
        if hook.pass_filenames and files:
            # 将相对路径转换为绝对路径
            abs_files = [os.path.join(git_root, f) for f in files]
            cmd_parts.extend(abs_files)

        try:
            result = subprocess.run(
                cmd_parts,
                cwd=git_root,
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )

            duration = time.monotonic() - start_time

            if result.returncode == 0:
                status = HookStatus.PASSED
            else:
                status = HookStatus.FAILED

            return HookResult(
                hook_id=hook.id,
                hook_name=hook.name,
                status=status,
                duration=duration,
                output=result.stdout,
                error_output=result.stderr,
                files_checked=len(files),
                return_code=result.returncode,
            )

        except subprocess.TimeoutExpired:
            duration = time.monotonic() - start_time
            return HookResult(
                hook_id=hook.id,
                hook_name=hook.name,
                status=HookStatus.TIMEOUT,
                duration=duration,
                error_output=f"Hook 执行超时（超过 {self.timeout} 秒）",
                files_checked=len(files),
            )
        except Exception as e:
            duration = time.monotonic() - start_time
            return HookResult(
                hook_id=hook.id,
                hook_name=hook.name,
                status=HookStatus.ERROR,
                duration=duration,
                error_output=str(e),
                files_checked=len(files),
            )

    def run(
        self,
        hook_ids: Optional[list[str]] = None,
        all_files: bool = False,
        staged_only: bool = True,
    ) -> RunResult:
        """运行所有或指定的 hooks。

        Args:
            hook_ids: 指定运行的 hook ID 列表（None 表示运行全部）
            all_files: 是否对所有文件运行（不只是暂存区）
            staged_only: 是否只对暂存区文件运行

        Returns:
            RunResult 整体执行结果
        """
        start_time = time.monotonic()
        results: list[HookResult] = []

        try:
            git_root = find_git_root()
        except Exception as e:
            console.print(f"[red]错误: {e}[/red]")
            return RunResult(results=[], total_duration=0.0)

        # 获取文件列表
        if all_files:
            file_list = get_all_tracked_files(git_root)
        elif staged_only:
            file_list = get_staged_files(git_root)
        else:
            file_list = get_staged_files(git_root)

        if not file_list:
            console.print("[yellow]没有文件需要检查。[/yellow]")
            return RunResult(results=[], total_duration=0.0)

        # 收集需要执行的 hooks
        hooks_to_run: list[tuple[HookConfig, RepoConfig]] = []
        for repo in self.config.repos:
            for hook in repo.hooks:
                if hook_ids and hook.id not in hook_ids:
                    continue
                hooks_to_run.append((hook, repo))

        if not hooks_to_run:
            console.print("[yellow]没有找到需要运行的 hooks。[/yellow]")
            return RunResult(results=[], total_duration=0.0)

        # 并行执行 hooks
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures: dict[Future, tuple[HookConfig, RepoConfig]] = {}

            for hook, repo in hooks_to_run:
                # 过滤文件
                filtered_files = self._filter_files(
                    file_list,
                    hook,
                    global_files=self.config.files,
                    global_exclude=self.config.exclude,
                )
                future = executor.submit(
                    self._execute_hook, hook, repo, filtered_files, git_root
                )
                futures[future] = (hook, repo)

            for future in as_completed(futures):
                try:
                    result = future.result()
                    results.append(result)

                    # 记录性能数据
                    if self.perf_tracker:
                        self.perf_tracker.record_hook_run(result)

                except Exception as e:
                    hook, _ = futures[future]
                    results.append(HookResult(
                        hook_id=hook.id,
                        hook_name=hook.name,
                        status=HookStatus.ERROR,
                        error_output=str(e),
                    ))

        total_duration = time.monotonic() - start_time

        # 统计结果
        run_result = RunResult(
            results=results,
            total_duration=total_duration,
            passed_count=sum(1 for r in results if r.status == HookStatus.PASSED),
            failed_count=sum(1 for r in results if r.status == HookStatus.FAILED),
            skipped_count=sum(1 for r in results if r.status == HookStatus.SKIPPED),
            error_count=sum(
                1 for r in results
                if r.status in (HookStatus.ERROR, HookStatus.TIMEOUT)
            ),
        )

        return run_result


def format_run_result(result: RunResult) -> None:
    """格式化输出执行结果到终端。

    Args:
        result: 整体执行结果
    """
    # 输出每个 hook 的结果
    for r in result.results:
        if r.status == HookStatus.PASSED:
            console.print(
                f"  [green]PASS[/green] [bold]{r.hook_name}[/bold] "
                f"({r.hook_id}) - {r.duration:.2f}s - {r.files_checked} 个文件"
            )
        elif r.status == HookStatus.FAILED:
            console.print(
                f"  [red]FAIL[/red] [bold]{r.hook_name}[/bold] "
                f"({r.hook_id}) - {r.duration:.2f}s - {r.files_checked} 个文件"
            )
            if r.error_output:
                for line in r.error_output.strip().split("\n"):
                    console.print(f"    [red]{line}[/red]")
            if r.output:
                for line in r.output.strip().split("\n"):
                    console.print(f"    {line}")
        elif r.status == HookStatus.SKIPPED:
            console.print(
                f"  [dim]SKIP[/dim] [bold]{r.hook_name}[/bold] ({r.hook_id})"
            )
        elif r.status == HookStatus.TIMEOUT:
            console.print(
                f"  [yellow]TIMEOUT[/yellow] [bold]{r.hook_name}[/bold] "
                f"({r.hook_id}) - {r.duration:.2f}s"
            )
            if r.error_output:
                console.print(f"    [yellow]{r.error_output}[/yellow]")
        elif r.status == HookStatus.ERROR:
            console.print(
                f"  [red]ERROR[/red] [bold]{r.hook_name}[/bold] ({r.hook_id})"
            )
            if r.error_output:
                console.print(f"    [red]{r.error_output}[/red]")

    # 输出汇总
    console.print()
    parts = []
    if result.passed_count:
        parts.append(f"[green]{result.passed_count} 通过[/green]")
    if result.failed_count:
        parts.append(f"[red]{result.failed_count} 失败[/red]")
    if result.skipped_count:
        parts.append(f"[dim]{result.skipped_count} 跳过[/dim]")
    if result.error_count:
        parts.append(f"[red]{result.error_count} 错误[/red]")

    summary = ", ".join(parts) if parts else "无结果"
    console.print(f"[bold]结果:[/bold] {summary}")
    console.print(f"[bold]耗时:[/bold] {result.total_duration:.2f}s")

    if not result.success:
        console.print("\n[red]部分 hooks 未通过，请修复后重新提交。[/red]")
    else:
        console.print("\n[green]所有 hooks 均已通过。[/green]")
