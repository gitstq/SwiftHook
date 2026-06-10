"""SwiftHook Git 操作模块测试。"""

import os
import tempfile
from unittest.mock import patch, MagicMock

import pytest

from swift_hook.git import (
    GitError,
    NotInGitRepoError,
    detect_project_languages,
    find_git_root,
    get_all_tracked_files,
    get_staged_files,
    install_hook_script,
    is_git_repo,
    uninstall_hook_script,
)


class TestFindGitRoot:
    """Git 仓库根目录查找测试。"""

    @patch("os.path.isdir")
    def test_find_git_root_finds_git_dir(self, mock_isdir: MagicMock) -> None:
        """测试找到 .git 目录。"""
        mock_isdir.return_value = True
        with patch("os.getcwd", return_value="/project"):
            result = find_git_root("/project")
            assert result == "/project"

    @patch("os.path.isdir")
    def test_find_git_root_not_found(self, mock_isdir: MagicMock) -> None:
        """测试未找到 .git 目录抛出异常。"""
        mock_isdir.return_value = False
        with pytest.raises(NotInGitRepoError):
            find_git_root("/nonexistent")


class TestIsGitRepo:
    """Git 仓库检测测试。"""

    @patch("swift_hook.git.find_git_root")
    def test_is_git_repo_true(self, mock_find: MagicMock) -> None:
        """测试在 Git 仓库中返回 True。"""
        mock_find.return_value = "/project"
        assert is_git_repo("/project") is True

    @patch("swift_hook.git.find_git_root")
    def test_is_git_repo_false(self, mock_find: MagicMock) -> None:
        """测试不在 Git 仓库中返回 False。"""
        mock_find.side_effect = NotInGitRepoError("not in repo")
        assert is_git_repo("/nonexistent") is False


class TestGetStagedFiles:
    """暂存区文件获取测试。"""

    @patch("swift_hook.git.run_command")
    @patch("swift_hook.git.find_git_root")
    def test_get_staged_files_success(
        self,
        mock_root: MagicMock,
        mock_run: MagicMock,
    ) -> None:
        """测试成功获取暂存区文件。"""
        mock_root.return_value = "/project"
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout="file1.py\nfile2.py\n",
            stderr="",
        )
        files = get_staged_files("/project")
        assert files == ["file1.py", "file2.py"]

    @patch("swift_hook.git.run_command")
    @patch("swift_hook.git.find_git_root")
    def test_get_staged_files_empty(
        self,
        mock_root: MagicMock,
        mock_run: MagicMock,
    ) -> None:
        """测试暂存区为空。"""
        mock_root.return_value = "/project"
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout="",
            stderr="",
        )
        files = get_staged_files("/project")
        assert files == []

    @patch("swift_hook.git.run_command")
    @patch("swift_hook.git.find_git_root")
    def test_get_staged_files_error(
        self,
        mock_root: MagicMock,
        mock_run: MagicMock,
    ) -> None:
        """测试获取暂存区文件失败。"""
        mock_root.return_value = "/project"
        mock_run.return_value = MagicMock(
            returncode=1,
            stdout="",
            stderr="error",
        )
        with pytest.raises(GitError):
            get_staged_files("/project")


class TestGetAllTrackedFiles:
    """所有跟踪文件获取测试。"""

    @patch("swift_hook.git.run_command")
    @patch("swift_hook.git.find_git_root")
    def test_get_all_tracked_files(
        self,
        mock_root: MagicMock,
        mock_run: MagicMock,
    ) -> None:
        """测试获取所有跟踪文件。"""
        mock_root.return_value = "/project"
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout="a.py\nb.py\nc.txt\n",
            stderr="",
        )
        files = get_all_tracked_files("/project")
        assert files == ["a.py", "b.py", "c.txt"]


class TestDetectProjectLanguages:
    """项目语言检测测试。"""

    @patch("swift_hook.git.get_all_tracked_files")
    @patch("swift_hook.git.find_git_root")
    def test_detect_python_project(
        self,
        mock_root: MagicMock,
        mock_files: MagicMock,
    ) -> None:
        """测试检测 Python 项目。"""
        mock_root.return_value = "/project"
        mock_files.return_value = [
            "main.py",
            "utils.py",
            "config.py",
            "README.md",
            "setup.cfg",
        ]
        languages = detect_project_languages("/project")
        assert "Python" in languages
        assert languages["Python"] > 0.5

    @patch("swift_hook.git.get_all_tracked_files")
    @patch("swift_hook.git.find_git_root")
    def test_detect_empty_project(
        self,
        mock_root: MagicMock,
        mock_files: MagicMock,
    ) -> None:
        """测试空项目。"""
        mock_root.return_value = "/project"
        mock_files.return_value = []
        languages = detect_project_languages("/project")
        assert languages == {}

    @patch("swift_hook.git.get_all_tracked_files")
    @patch("swift_hook.git.find_git_root")
    def test_detect_dockerfile(
        self,
        mock_root: MagicMock,
        mock_files: MagicMock,
    ) -> None:
        """测试检测 Dockerfile。"""
        mock_root.return_value = "/project"
        mock_files.return_value = [
            "Dockerfile",
            "main.py",
        ]
        languages = detect_project_languages("/project")
        assert "Dockerfile" in languages


class TestInstallHookScript:
    """Hook 脚本安装测试。"""

    @patch("swift_hook.git.find_git_root")
    def test_install_hook_script(self, mock_root: MagicMock, tmp_path: object) -> None:
        """测试安装 hook 脚本。"""
        git_root = str(tmp_path)
        hooks_dir = os.path.join(git_root, ".git", "hooks")
        os.makedirs(hooks_dir, exist_ok=True)

        mock_root.return_value = git_root
        hook_path = install_hook_script(git_root)

        assert os.path.isfile(hook_path)
        # 检查可执行权限
        assert os.access(hook_path, os.X_OK)

        # 检查内容
        with open(hook_path, "r") as f:
            content = f.read()
        assert "SwiftHook" in content
        assert "swifthook run" in content


class TestUninstallHookScript:
    """Hook 脚本卸载测试。"""

    def test_uninstall_swifthook_hook(self, tmp_path: object) -> None:
        """测试卸载 SwiftHook 创建的 hook。"""
        hooks_dir = os.path.join(str(tmp_path), ".git", "hooks")
        os.makedirs(hooks_dir, exist_ok=True)
        hook_path = os.path.join(hooks_dir, "pre-commit")

        # 创建 SwiftHook hook
        with open(hook_path, "w") as f:
            f.write("#!/bin/sh\n# SwiftHook pre-commit hook\n")

        result = uninstall_hook_script(str(tmp_path))
        assert result is True
        assert not os.path.isfile(hook_path)

    def test_uninstall_non_swifthook_hook(self, tmp_path: object) -> None:
        """测试不删除非 SwiftHook 创建的 hook。"""
        hooks_dir = os.path.join(str(tmp_path), ".git", "hooks")
        os.makedirs(hooks_dir, exist_ok=True)
        hook_path = os.path.join(hooks_dir, "pre-commit")

        # 创建非 SwiftHook hook
        with open(hook_path, "w") as f:
            f.write("#!/bin/sh\n# Custom hook\n")

        result = uninstall_hook_script(str(tmp_path))
        assert result is False
        assert os.path.isfile(hook_path)

    def test_uninstall_no_hook(self, tmp_path: object) -> None:
        """测试没有 hook 文件时。"""
        result = uninstall_hook_script(str(tmp_path))
        assert result is False
