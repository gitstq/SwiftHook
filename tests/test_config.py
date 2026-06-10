"""SwiftHook 配置解析模块测试。"""

import os
import tempfile

import pytest
import yaml

from swift_hook.config import (
    ConfigError,
    HookConfig,
    PreCommitConfig,
    RepoConfig,
    generate_default_config,
    get_all_hooks,
    load_config,
    parse_hook_config,
    parse_repo_config,
    validate_config,
)


class TestHookConfig:
    """HookConfig 测试类。"""

    def test_parse_minimal_hook(self) -> None:
        """测试解析最小 hook 配置。"""
        data = {"id": "test-hook"}
        hook = parse_hook_config(data)
        assert hook.id == "test-hook"
        assert hook.name == "test-hook"  # 默认等于 id
        assert hook.entry == ""
        assert hook.language == "system"
        assert hook.args == []
        assert hook.pass_filenames is True

    def test_parse_full_hook(self) -> None:
        """测试解析完整 hook 配置。"""
        data = {
            "id": "my-hook",
            "name": "My Hook",
            "entry": "python check.py",
            "language": "python",
            "files": r"\.py$",
            "exclude": r"^tests/",
            "args": ["--strict", "--verbose"],
            "pass_filenames": False,
            "always_run": True,
        }
        hook = parse_hook_config(data)
        assert hook.id == "my-hook"
        assert hook.name == "My Hook"
        assert hook.entry == "python check.py"
        assert hook.language == "python"
        assert hook.files == r"\.py$"
        assert hook.exclude == r"^tests/"
        assert hook.args == ["--strict", "--verbose"]
        assert hook.pass_filenames is False
        assert hook.always_run is True

    def test_parse_hook_missing_id(self) -> None:
        """测试缺少 id 字段时抛出异常。"""
        with pytest.raises(ConfigError, match="id"):
            parse_hook_config({"name": "test"})

    def test_parse_hook_invalid_type(self) -> None:
        """测试非字典类型抛出异常。"""
        with pytest.raises(ConfigError, match="字典"):
            parse_hook_config("not-a-dict")


class TestRepoConfig:
    """RepoConfig 测试类。"""

    def test_parse_remote_repo(self) -> None:
        """测试解析远程 repo 配置。"""
        data = {
            "repo": "https://github.com/example/hooks",
            "rev": "v1.0.0",
            "hooks": [
                {"id": "hook-1", "name": "Hook One"},
                {"id": "hook-2"},
            ],
        }
        repo = parse_repo_config(data)
        assert repo.repo == "https://github.com/example/hooks"
        assert repo.rev == "v1.0.0"
        assert repo.is_local is False
        assert len(repo.hooks) == 2
        assert repo.hooks[0].id == "hook-1"
        assert repo.hooks[1].id == "hook-2"

    def test_parse_local_repo(self) -> None:
        """测试解析本地 repo 配置。"""
        data = {
            "repo": "local",
            "hooks": [
                {"id": "local-hook", "entry": "echo hello"},
            ],
        }
        repo = parse_repo_config(data)
        assert repo.is_local is True
        assert len(repo.hooks) == 1

    def test_parse_repo_missing_repo_field(self) -> None:
        """测试缺少 repo 字段时抛出异常。"""
        with pytest.raises(ConfigError, match="repo"):
            parse_repo_config({"rev": "v1.0"})


class TestLoadConfig:
    """配置文件加载测试类。"""

    def test_load_valid_config(self, tmp_path: object) -> None:
        """测试加载有效配置文件。"""
        config_data = {
            "repos": [
                {
                    "repo": "local",
                    "hooks": [
                        {"id": "test-hook", "entry": "echo test"},
                    ],
                }
            ]
        }
        config_file = os.path.join(str(tmp_path), ".pre-commit-config.yaml")
        with open(config_file, "w") as f:
            yaml.dump(config_data, f)

        config = load_config(config_file)
        assert len(config.repos) == 1
        assert config.repos[0].is_local is True
        assert config.repos[0].hooks[0].id == "test-hook"

    def test_load_nonexistent_config(self) -> None:
        """测试加载不存在的配置文件。"""
        with pytest.raises(ConfigError, match="不存在"):
            load_config("/nonexistent/path/config.yaml")

    def test_load_empty_config(self, tmp_path: object) -> None:
        """测试加载空配置文件。"""
        config_file = os.path.join(str(tmp_path), ".pre-commit-config.yaml")
        with open(config_file, "w") as f:
            f.write("")

        config = load_config(config_file)
        assert config.repos == []

    def test_load_config_with_global_filters(self, tmp_path: object) -> None:
        """测试加载带全局过滤的配置文件。"""
        config_data = {
            "files": r"\.py$",
            "exclude": r"^migrations/",
            "repos": [],
        }
        config_file = os.path.join(str(tmp_path), ".pre-commit-config.yaml")
        with open(config_file, "w") as f:
            yaml.dump(config_data, f)

        config = load_config(config_file)
        assert config.files == r"\.py$"
        assert config.exclude == r"^migrations/"


class TestValidateConfig:
    """配置验证测试类。"""

    def test_validate_empty_config(self) -> None:
        """测试验证空配置。"""
        config = PreCommitConfig()
        errors = validate_config(config)
        assert len(errors) == 1
        assert "没有定义任何 repo" in errors[0]

    def test_validate_valid_config(self) -> None:
        """测试验证有效配置。"""
        config = PreCommitConfig(repos=[
            RepoConfig(
                repo="local",
                hooks=[HookConfig(id="test", entry="echo")],
                is_local=True,
            )
        ])
        errors = validate_config(config)
        assert errors == []

    def test_validate_remote_repo_without_rev(self) -> None:
        """测试远程 repo 缺少 rev 字段。"""
        config = PreCommitConfig(repos=[
            RepoConfig(
                repo="https://github.com/example/hooks",
                hooks=[HookConfig(id="test")],
            )
        ])
        errors = validate_config(config)
        assert any("rev" in e for e in errors)

    def test_validate_local_hook_without_entry(self) -> None:
        """测试本地 hook 缺少 entry 字段。"""
        config = PreCommitConfig(repos=[
            RepoConfig(
                repo="local",
                hooks=[HookConfig(id="test")],
                is_local=True,
            )
        ])
        errors = validate_config(config)
        assert any("entry" in e for e in errors)


class TestGenerateDefaultConfig:
    """默认配置生成测试类。"""

    def test_generate_returns_string(self) -> None:
        """测试生成配置返回字符串。"""
        content = generate_default_config()
        assert isinstance(content, str)
        assert "repos:" in content
        assert "local" in content

    def test_generate_contains_expected_hooks(self) -> None:
        """测试生成配置包含预期的 hooks。"""
        content = generate_default_config()
        assert "trailing-whitespace" in content
        assert "check-yaml" in content
        assert "check-json" in content


class TestGetAllHooks:
    """获取所有 hooks 测试类。"""

    def test_get_all_hooks(self) -> None:
        """测试获取所有 hooks。"""
        config = PreCommitConfig(repos=[
            RepoConfig(
                repo="local",
                hooks=[
                    HookConfig(id="hook-1"),
                    HookConfig(id="hook-2"),
                ],
                is_local=True,
            ),
            RepoConfig(
                repo="https://github.com/example",
                rev="v1.0",
                hooks=[HookConfig(id="hook-3")],
            ),
        ])
        hooks = get_all_hooks(config)
        assert len(hooks) == 3
        assert [h.id for h in hooks] == ["hook-1", "hook-2", "hook-3"]
