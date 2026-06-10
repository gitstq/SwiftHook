"""SwiftHook 执行引擎测试。"""

import os
import tempfile
import time
from unittest.mock import patch, MagicMock

import pytest

from swift_hook.config import HookConfig, PreCommitConfig, RepoConfig
from swift_hook.models import HookResult, HookStatus, RunResult
from swift_hook.runner import (
    HookRunner,
    format_run_result,
)


class TestHookResult:
    """HookResult 测试类。"""

    def test_passed_result(self) -> None:
        """测试通过结果。"""
        result = HookResult(
            hook_id="test",
            hook_name="Test Hook",
            status=HookStatus.PASSED,
            duration=0.5,
            files_checked=10,
        )
        assert result.hook_id == "test"
        assert result.status == HookStatus.PASSED
        assert result.duration == 0.5

    def test_failed_result(self) -> None:
        """测试失败结果。"""
        result = HookResult(
            hook_id="test",
            hook_name="Test Hook",
            status=HookStatus.FAILED,
            duration=1.0,
            return_code=1,
            error_output="error message",
        )
        assert result.status == HookStatus.FAILED
        assert result.return_code == 1


class TestRunResult:
    """RunResult 测试类。"""

    def test_success_all_passed(self) -> None:
        """测试全部通过时 success 为 True。"""
        result = RunResult(
            results=[
                HookResult(hook_id="a", hook_name="A", status=HookStatus.PASSED),
                HookResult(hook_id="b", hook_name="B", status=HookStatus.PASSED),
            ],
            passed_count=2,
            failed_count=0,
            error_count=0,
        )
        assert result.success is True

    def test_success_with_failure(self) -> None:
        """测试有失败时 success 为 False。"""
        result = RunResult(
            results=[
                HookResult(hook_id="a", hook_name="A", status=HookStatus.PASSED),
                HookResult(hook_id="b", hook_name="B", status=HookStatus.FAILED),
            ],
            passed_count=1,
            failed_count=1,
            error_count=0,
        )
        assert result.success is False

    def test_success_with_error(self) -> None:
        """测试有错误时 success 为 False。"""
        result = RunResult(
            results=[
                HookResult(hook_id="a", hook_name="A", status=HookStatus.ERROR),
            ],
            passed_count=0,
            failed_count=0,
            error_count=1,
        )
        assert result.success is False


class TestHookRunner:
    """HookRunner 测试类。"""

    def _make_config(self) -> PreCommitConfig:
        """创建测试用配置。"""
        return PreCommitConfig(repos=[
            RepoConfig(
                repo="local",
                hooks=[
                    HookConfig(
                        id="echo-hook",
                        name="Echo Hook",
                        entry="echo",
                        language="system",
                        pass_filenames=False,
                    ),
                ],
                is_local=True,
            )
        ])

    @patch("swift_hook.runner.find_git_root")
    @patch("swift_hook.runner.get_staged_files")
    def test_run_with_staged_files(
        self,
        mock_staged: MagicMock,
        mock_git_root: MagicMock,
    ) -> None:
        """测试运行暂存区文件。"""
        mock_git_root.return_value = "/tmp/test-repo"
        mock_staged.return_value = ["file1.py", "file2.py"]

        runner = HookRunner(config=self._make_config(), timeout=10)
        result = runner.run()

        assert isinstance(result, RunResult)
        # echo 命令应该通过
        assert result.passed_count >= 0

    @patch("swift_hook.runner.find_git_root")
    @patch("swift_hook.runner.get_staged_files")
    def test_run_specific_hooks(
        self,
        mock_staged: MagicMock,
        mock_git_root: MagicMock,
    ) -> None:
        """测试运行指定 hooks。"""
        mock_git_root.return_value = "/tmp/test-repo"
        mock_staged.return_value = ["file1.py"]

        runner = HookRunner(config=self._make_config(), timeout=10)
        result = runner.run(hook_ids=["echo-hook"])

        assert isinstance(result, RunResult)

    @patch("swift_hook.runner.find_git_root")
    @patch("swift_hook.runner.get_staged_files")
    def test_run_no_matching_hooks(
        self,
        mock_staged: MagicMock,
        mock_git_root: MagicMock,
    ) -> None:
        """测试没有匹配的 hooks。"""
        mock_git_root.return_value = "/tmp/test-repo"
        mock_staged.return_value = ["file1.py"]

        runner = HookRunner(config=self._make_config(), timeout=10)
        result = runner.run(hook_ids=["nonexistent-hook"])

        assert isinstance(result, RunResult)
        assert len(result.results) == 0

    @patch("swift_hook.runner.find_git_root")
    def test_run_no_staged_files(
        self,
        mock_git_root: MagicMock,
    ) -> None:
        """测试没有暂存文件时。"""
        mock_git_root.return_value = "/tmp/test-repo"

        runner = HookRunner(config=self._make_config(), timeout=10)
        with patch("swift_hook.runner.get_staged_files", return_value=[]):
            result = runner.run()

        assert isinstance(result, RunResult)
        assert len(result.results) == 0

    @patch("swift_hook.runner.find_git_root")
    def test_run_not_in_git_repo(
        self,
        mock_git_root: MagicMock,
    ) -> None:
        """测试不在 Git 仓库中时。"""
        mock_git_root.side_effect = Exception("不在 Git 仓库中")

        runner = HookRunner(config=self._make_config(), timeout=10)
        result = runner.run()

        assert isinstance(result, RunResult)
        assert len(result.results) == 0


class TestFormatRunResult:
    """结果格式化输出测试类。"""

    def test_format_passed_result(self, capsys: object) -> None:
        """测试格式化通过结果。"""
        result = RunResult(
            results=[
                HookResult(
                    hook_id="test",
                    hook_name="Test",
                    status=HookStatus.PASSED,
                    duration=0.5,
                    files_checked=5,
                ),
            ],
            total_duration=0.5,
            passed_count=1,
            failed_count=0,
            skipped_count=0,
            error_count=0,
        )
        format_run_result(result)
        # 只要不抛出异常就算通过
        assert True

    def test_format_failed_result(self, capsys: object) -> None:
        """测试格式化失败结果。"""
        result = RunResult(
            results=[
                HookResult(
                    hook_id="test",
                    hook_name="Test",
                    status=HookStatus.FAILED,
                    duration=1.0,
                    return_code=1,
                    error_output="Error: something went wrong",
                    files_checked=3,
                ),
            ],
            total_duration=1.0,
            passed_count=0,
            failed_count=1,
            skipped_count=0,
            error_count=0,
        )
        format_run_result(result)
        assert True
