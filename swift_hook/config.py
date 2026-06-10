"""SwiftHook 配置解析模块

解析 .pre-commit-config.yaml 格式的配置文件，支持 repos、hooks、args、exclude、files 等字段。
兼容 pre-commit 框架的配置格式，同时支持本地 hooks。
"""

import os
from dataclasses import dataclass, field
from typing import Any, Optional

import yaml
from yaml import YAMLError

from .utils import get_config_path, resolve_path


class ConfigError(Exception):
    """配置解析异常。"""
    pass


@dataclass
class HookConfig:
    """单个 hook 的配置信息。"""
    id: str
    name: str = ""
    entry: str = ""
    language: str = "system"
    files: Optional[str] = None
    exclude: Optional[str] = None
    args: list[str] = field(default_factory=list)
    pass_filenames: bool = True
    verbose: bool = False
    stages: list[str] = field(default_factory=lambda: ["commit"])
    always_run: bool = False
    require_serial: bool = False

    def __post_init__(self) -> None:
        """初始化后处理，确保 name 有默认值。"""
        if not self.name:
            self.name = self.id


@dataclass
class RepoConfig:
    """单个 repo 的配置信息。"""
    repo: str
    rev: str = ""
    hooks: list[HookConfig] = field(default_factory=list)
    is_local: bool = False


@dataclass
class PreCommitConfig:
    """完整的 .pre-commit-config.yaml 配置。"""
    repos: list[RepoConfig] = field(default_factory=list)
    config_file: str = ""
    minimum_pre_commit_version: str = ""
    default_stages: list[str] = field(default_factory=lambda: ["commit"])
    fail_fast: bool = False
    ci: Optional[dict[str, Any]] = None
    files: Optional[str] = None
    exclude: Optional[str] = None


def parse_hook_config(hook_data: dict[str, Any]) -> HookConfig:
    """解析单个 hook 的配置数据。

    Args:
        hook_data: hook 的原始字典数据

    Returns:
        HookConfig 对象

    Raises:
        ConfigError: 配置数据无效
    """
    if not isinstance(hook_data, dict):
        raise ConfigError(f"hook 配置必须是字典类型，实际类型: {type(hook_data)}")

    if "id" not in hook_data:
        raise ConfigError("hook 配置缺少必需字段 'id'")

    try:
        return HookConfig(
            id=str(hook_data["id"]),
            name=str(hook_data.get("name", "")),
            entry=str(hook_data.get("entry", "")),
            language=str(hook_data.get("language", "system")),
            files=str(hook_data["files"]) if hook_data.get("files") else None,
            exclude=str(hook_data["exclude"]) if hook_data.get("exclude") else None,
            args=[str(a) for a in hook_data.get("args", [])],
            pass_filenames=bool(hook_data.get("pass_filenames", True)),
            verbose=bool(hook_data.get("verbose", False)),
            stages=[str(s) for s in hook_data.get("stages", ["commit"])],
            always_run=bool(hook_data.get("always_run", False)),
            require_serial=bool(hook_data.get("require_serial", False)),
        )
    except (TypeError, ValueError) as e:
        raise ConfigError(f"解析 hook 配置失败: {e}")


def parse_repo_config(repo_data: dict[str, Any]) -> RepoConfig:
    """解析单个 repo 的配置数据。

    Args:
        repo_data: repo 的原始字典数据

    Returns:
        RepoConfig 对象

    Raises:
        ConfigError: 配置数据无效
    """
    if not isinstance(repo_data, dict):
        raise ConfigError(f"repo 配置必须是字典类型，实际类型: {type(repo_data)}")

    if "repo" not in repo_data:
        raise ConfigError("repo 配置缺少必需字段 'repo'")

    repo_url = str(repo_data["repo"])
    is_local = repo_url == "local"

    hooks: list[HookConfig] = []
    for hook_data in repo_data.get("hooks", []):
        try:
            hook = parse_hook_config(hook_data)
            hooks.append(hook)
        except ConfigError as e:
            raise ConfigError(f"repo '{repo_url}' 中的 hook 解析失败: {e}")

    return RepoConfig(
        repo=repo_url,
        rev=str(repo_data.get("rev", "")),
        hooks=hooks,
        is_local=is_local,
    )


def load_config(config_path: Optional[str] = None) -> PreCommitConfig:
    """加载并解析 .pre-commit-config.yaml 配置文件。

    Args:
        config_path: 配置文件路径（默认为当前目录下的 .pre-commit-config.yaml）

    Returns:
        PreCommitConfig 对象

    Raises:
        ConfigError: 配置文件不存在、解析失败或格式无效
    """
    if config_path is None:
        config_path = get_config_path()

    abs_path = resolve_path(config_path)

    if not os.path.isfile(abs_path):
        raise ConfigError(f"配置文件不存在: {abs_path}")

    try:
        with open(abs_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except YAMLError as e:
        raise ConfigError(f"YAML 解析失败: {e}")
    except OSError as e:
        raise ConfigError(f"读取配置文件失败: {e}")

    if data is None:
        data = {}

    if not isinstance(data, dict):
        raise ConfigError(f"配置文件顶层必须是字典类型，实际类型: {type(data)}")

    # 解析 repos
    repos: list[RepoConfig] = []
    for repo_data in data.get("repos", []):
        try:
            repo = parse_repo_config(repo_data)
            repos.append(repo)
        except ConfigError as e:
            raise ConfigError(str(e))

    return PreCommitConfig(
        repos=repos,
        config_file=abs_path,
        minimum_pre_commit_version=str(data.get("minimum_pre_commit_version", "")),
        default_stages=[str(s) for s in data.get("default_stages", ["commit"])],
        fail_fast=bool(data.get("fail_fast", False)),
        ci=data.get("ci"),
        files=str(data["files"]) if data.get("files") else None,
        exclude=str(data["exclude"]) if data.get("exclude") else None,
    )


def validate_config(config: PreCommitConfig) -> list[str]:
    """验证配置文件的有效性。

    Args:
        config: 已解析的配置对象

    Returns:
        错误信息列表，空列表表示配置有效
    """
    errors: list[str] = []

    if not config.repos:
        errors.append("配置文件中没有定义任何 repo")

    for repo in config.repos:
        if not repo.is_local and not repo.rev:
            errors.append(f"repo '{repo.repo}' 缺少 'rev' 字段")

        if not repo.hooks:
            errors.append(f"repo '{repo.repo}' 没有定义任何 hook")

        for hook in repo.hooks:
            if repo.is_local and not hook.entry:
                errors.append(
                    f"本地 repo 的 hook '{hook.id}' 缺少 'entry' 字段"
                )

    return errors


def generate_default_config() -> str:
    """生成默认的 .pre-commit-config.yaml 模板内容。

    Returns:
        配置文件的字符串内容
    """
    template = """\
# SwiftHook 配置文件
# 兼容 .pre-commit-config.yaml 格式
# 更多信息: https://swifthook.dev

minimum_pre_commit_version: "2.17.0"

# 全局文件过滤
# files: '^.*\\.py$'
# exclude: '^tests/'

repos:
  # 本地 hooks 示例
  - repo: local
    hooks:
      - id: trailing-whitespace
        name: 检测行尾空白
        entry: swifthook-examples trailing_whitespace
        language: system
        types: [text]

      - id: check-yaml
        name: 检查 YAML 语法
        entry: swifthook-examples check_yaml
        language: system
        files: '\\.(ya?ml)$'

      - id: check-json
        name: 检查 JSON 语法
        entry: swifthook-examples check_json
        language: system
        files: '\\.json$'

  # 社区 hooks（取消注释以启用）
  # - repo: https://github.com/pre-commit/pre-commit-hooks
  #   rev: v4.5.0
  #   hooks:
  #     - id: trailing-whitespace
  #     - id: end-of-file-fixer
  #     - id: check-yaml
  #     - id: check-json
  #     - id: check-added-large-files
  #       args: ['--maxkb=500']
"""
    return template


def get_all_hooks(config: PreCommitConfig) -> list[HookConfig]:
    """从配置中获取所有 hooks 列表。

    Args:
        config: 已解析的配置对象

    Returns:
        所有 HookConfig 对象的列表
    """
    hooks: list[HookConfig] = []
    for repo in config.repos:
        hooks.extend(repo.hooks)
    return hooks


def find_hook_by_id(config: PreCommitConfig, hook_id: str) -> Optional[HookConfig]:
    """根据 ID 查找特定的 hook。

    Args:
        config: 已解析的配置对象
        hook_id: hook 的 ID

    Returns:
        找到的 HookConfig 对象，未找到则返回 None
    """
    for repo in config.repos:
        for hook in repo.hooks:
            if hook.id == hook_id:
                return hook
    return None
