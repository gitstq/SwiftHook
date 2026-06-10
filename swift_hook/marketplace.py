"""SwiftHook 社区 Hooks 市场模块

提供内置热门 hooks 数据库，支持分类浏览、搜索和一键添加到配置文件。
"""

from dataclasses import dataclass, field
from typing import Optional

from rich.console import Console
from rich.table import Table
from rich.prompt import Confirm

from .config import load_config, ConfigError, PreCommitConfig, RepoConfig, HookConfig
from .utils import get_config_path, resolve_path

console = Console()


@dataclass
class MarketplaceHook:
    """市场中的 hook 条目。"""
    hook_id: str
    name: str
    description: str
    repo: str
    rev: str
    category: str
    language: str = "system"
    args: list[str] = field(default_factory=list)
    files: Optional[str] = None
    popularity: int = 0  # 热度评分（0-100）
    tags: list[str] = field(default_factory=list)


# 内置热门 hooks 数据库
MARKETPLACE_HOOKS: list[dict[str, object]] = [
    # 代码格式类
    {
        "hook_id": "trailing-whitespace",
        "name": "行尾空白修复",
        "description": "修复行尾多余空白字符和空行中的空白",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "category": "format",
        "popularity": 98,
        "tags": ["基础", "格式", "通用"],
    },
    {
        "hook_id": "end-of-file-fixer",
        "name": "文件末尾换行修复",
        "description": "确保文件以换行符结尾",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "category": "format",
        "popularity": 95,
        "tags": ["基础", "格式", "通用"],
    },
    {
        "hook_id": "black",
        "name": "Black 代码格式化",
        "description": "Python 代码自动格式化工具",
        "repo": "https://github.com/psf/black",
        "rev": "24.1.0",
        "category": "format",
        "language": "python",
        "popularity": 92,
        "tags": ["Python", "格式化", "主流"],
    },
    {
        "hook_id": "prettier",
        "name": "Prettier 格式化",
        "description": "JavaScript/TypeScript/CSS 等代码格式化",
        "repo": "https://github.com/pre-commit/mirrors-prettier",
        "rev": "v4.0.0",
        "category": "format",
        "language": "node",
        "popularity": 90,
        "tags": ["JavaScript", "TypeScript", "格式化"],
    },
    {
        "hook_id": "isort",
        "name": "Import 排序",
        "description": "Python import 语句自动排序和分组",
        "repo": "https://github.com/pycqa/isort",
        "rev": "5.13.2",
        "category": "format",
        "language": "python",
        "popularity": 85,
        "tags": ["Python", "Import", "格式化"],
    },
    {
        "hook_id": "gofmt",
        "name": "Go 格式化",
        "description": "Go 代码标准格式化工具",
        "repo": "https://github.com/dnephin/pre-commit-golang",
        "rev": "v0.5.1",
        "category": "format",
        "language": "go",
        "popularity": 80,
        "tags": ["Go", "格式化"],
    },
    {
        "hook_id": "rustfmt",
        "name": "Rust 格式化",
        "description": "Rust 代码标准格式化工具",
        "repo": "https://github.com/doublify/pre-commit-rust",
        "rev": "v1.0",
        "category": "format",
        "language": "rust",
        "popularity": 78,
        "tags": ["Rust", "格式化"],
    },

    # Lint 类
    {
        "hook_id": "check-yaml",
        "name": "YAML 语法检查",
        "description": "检查 YAML 文件语法有效性",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "category": "lint",
        "popularity": 93,
        "tags": ["YAML", "语法检查", "通用"],
    },
    {
        "hook_id": "check-json",
        "name": "JSON 语法检查",
        "description": "检查 JSON 文件语法有效性",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "category": "lint",
        "popularity": 88,
        "tags": ["JSON", "语法检查", "通用"],
    },
    {
        "hook_id": "check-toml",
        "name": "TOML 语法检查",
        "description": "检查 TOML 文件语法有效性",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "category": "lint",
        "popularity": 75,
        "tags": ["TOML", "语法检查"],
    },
    {
        "hook_id": "check-xml",
        "name": "XML 语法检查",
        "description": "检查 XML 文件语法有效性",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "category": "lint",
        "popularity": 65,
        "tags": ["XML", "语法检查"],
    },
    {
        "hook_id": "flake8",
        "name": "Flake8 检查",
        "description": "Python 代码风格和错误检查",
        "repo": "https://github.com/pycqa/flake8",
        "rev": "7.0.0",
        "category": "lint",
        "language": "python",
        "popularity": 90,
        "tags": ["Python", "Lint", "主流"],
    },
    {
        "hook_id": "eslint",
        "name": "ESLint 检查",
        "description": "JavaScript/TypeScript 代码检查",
        "repo": "https://github.com/pre-commit/mirrors-eslint",
        "rev": "v8.56.0",
        "category": "lint",
        "language": "node",
        "popularity": 91,
        "tags": ["JavaScript", "TypeScript", "Lint", "主流"],
    },
    {
        "hook_id": "mypy",
        "name": "Mypy 类型检查",
        "description": "Python 静态类型检查",
        "repo": "https://github.com/pre-commit/mirrors-mypy",
        "rev": "v1.8.0",
        "category": "lint",
        "language": "python",
        "popularity": 82,
        "tags": ["Python", "类型检查"],
    },
    {
        "hook_id": "pylint",
        "name": "Pylint 检查",
        "description": "Python 代码深度检查",
        "repo": "https://github.com/pycqa/pylint",
        "rev": "v3.0.3",
        "category": "lint",
        "language": "python",
        "popularity": 76,
        "tags": ["Python", "Lint"],
    },
    {
        "hook_id": "golangci-lint",
        "name": "GolangCI-Lint",
        "description": "Go 综合代码检查工具",
        "repo": "https://github.com/golangci/golangci-lint",
        "rev": "v1.55.2",
        "category": "lint",
        "language": "go",
        "popularity": 79,
        "tags": ["Go", "Lint"],
    },
    {
        "hook_id": "clippy",
        "name": "Clippy 检查",
        "description": "Rust 代码 Lint 工具",
        "repo": "https://github.com/doublify/pre-commit-rust",
        "rev": "v1.0",
        "category": "lint",
        "language": "rust",
        "popularity": 77,
        "tags": ["Rust", "Lint"],
    },
    {
        "hook_id": "shellcheck",
        "name": "ShellCheck",
        "description": "Shell 脚本静态分析",
        "repo": "https://github.com/shellcheck-py/shellcheck-py",
        "rev": "v0.9.0.7",
        "category": "lint",
        "popularity": 83,
        "tags": ["Shell", "静态分析"],
    },
    {
        "hook_id": "rubocop",
        "name": "RuboCop",
        "description": "Ruby 代码风格检查",
        "repo": "https://github.com/rubocop/rubocop",
        "rev": "v1.57.0",
        "category": "lint",
        "language": "ruby",
        "popularity": 70,
        "tags": ["Ruby", "Lint"],
    },

    # 安全类
    {
        "hook_id": "detect-private-key",
        "name": "私钥检测",
        "description": "防止意外提交私钥文件",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "category": "security",
        "popularity": 87,
        "tags": ["安全", "私钥", "通用"],
    },
    {
        "hook_id": "check-merge-conflict",
        "name": "合并冲突检测",
        "description": "检测文件中残留的合并冲突标记",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "category": "security",
        "popularity": 86,
        "tags": ["安全", "Git", "通用"],
    },
    {
        "hook_id": "check-added-large-files",
        "name": "大文件检测",
        "description": "防止意外提交大文件",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "category": "security",
        "popularity": 84,
        "tags": ["安全", "大文件", "通用"],
    },
    {
        "hook_id": "no-commit-to-branch",
        "name": "分支保护",
        "description": "防止直接提交到受保护分支",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "category": "security",
        "popularity": 72,
        "tags": ["安全", "Git", "分支"],
    },
    {
        "hook_id": "bandit",
        "name": "Bandit 安全检查",
        "description": "Python 代码安全漏洞扫描",
        "repo": "https://github.com/PyCQA/bandit",
        "rev": "1.7.7",
        "category": "security",
        "language": "python",
        "popularity": 74,
        "tags": ["Python", "安全", "扫描"],
    },

    # 性能类
    {
        "hook_id": "check-ast",
        "name": "AST 语法检查",
        "description": "检查 Python 文件 AST 语法有效性",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "category": "performance",
        "language": "python",
        "popularity": 68,
        "tags": ["Python", "AST", "快速"],
    },
    {
        "hook_id": "check-docstring-first",
        "name": "Docstring 位置检查",
        "description": "检查 docstring 是否在模块/类/函数开头",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "category": "performance",
        "language": "python",
        "popularity": 55,
        "tags": ["Python", "Docstring"],
    },
    {
        "hook_id": "double-quote-string-fixer",
        "name": "引号统一",
        "description": "将双引号统一为单引号",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "category": "performance",
        "language": "python",
        "popularity": 52,
        "tags": ["Python", "引号", "格式"],
    },
]


def _build_hook_objects() -> list[MarketplaceHook]:
    """从原始数据构建 MarketplaceHook 对象列表。

    Returns:
        MarketplaceHook 对象列表
    """
    hooks: list[MarketplaceHook] = []
    for data in MARKETPLACE_HOOKS:
        hooks.append(MarketplaceHook(
            hook_id=data["hook_id"],
            name=data["name"],
            description=data["description"],
            repo=data["repo"],
            rev=data["rev"],
            category=data["category"],
            language=str(data.get("language", "system")),
            args=[str(a) for a in data.get("args", [])],
            files=str(data["files"]) if data.get("files") else None,
            popularity=int(data.get("popularity", 0)),
            tags=[str(t) for t in data.get("tags", [])],
        ))
    return hooks


def browse_marketplace(
    category: Optional[str] = None,
    search: Optional[str] = None,
) -> list[MarketplaceHook]:
    """浏览社区 hooks 市场。

    Args:
        category: 按类别过滤（format/lint/security/performance）
        search: 搜索关键词

    Returns:
        匹配的 MarketplaceHook 列表
    """
    hooks = _build_hook_objects()

    if category:
        hooks = [h for h in hooks if h.category == category]

    if search:
        search_lower = search.lower()
        hooks = [
            h for h in hooks
            if (search_lower in h.hook_id.lower()
                or search_lower in h.name.lower()
                or search_lower in h.description.lower()
                or any(search_lower in tag.lower() for tag in h.tags))
        ]

    # 按热度排序
    hooks.sort(key=lambda h: h.popularity, reverse=True)
    return hooks


def display_marketplace(
    hooks: list[MarketplaceHook],
    show_details: bool = False,
) -> None:
    """以表格形式展示市场 hooks。

    Args:
        hooks: 待展示的 hooks 列表
        show_details: 是否显示详细信息
    """
    if not hooks:
        console.print("[yellow]没有找到匹配的 hooks。[/yellow]")
        return

    category_names: dict[str, str] = {
        "format": "代码格式",
        "lint": "代码检查",
        "security": "安全检查",
        "performance": "性能优化",
    }

    table = Table(
        title="SwiftHook Hooks 市场",
        show_header=True,
        header_style="bold magenta",
        padding=(0, 2),
    )
    table.add_column("Hook ID", style="cyan", min_width=25)
    table.add_column("名称", style="green", min_width=18)
    table.add_column("描述", min_width=30)
    table.add_column("类别", min_width=10)
    table.add_column("热度", justify="right", min_width=6)

    if show_details:
        table.add_column("标签", style="dim", min_width=20)

    for hook in hooks:
        cat_name = category_names.get(hook.category, hook.category)
        popularity_bar = _popularity_bar(hook.popularity)
        row = [
            hook.hook_id,
            hook.name,
            hook.description,
            cat_name,
            popularity_bar,
        ]
        if show_details:
            row.append(", ".join(hook.tags))
        table.add_row(*row)

    console.print(table)
    console.print(f"\n共 {len(hooks)} 个 hooks")


def _popularity_bar(popularity: int, max_len: int = 10) -> str:
    """生成热度条形图。

    Args:
        popularity: 热度值（0-100）
        max_len: 条形图最大长度

    Returns:
        热度条形图字符串
    """
    filled = int(popularity / 100 * max_len)
    empty = max_len - filled
    return f"{'█' * filled}{'░' * empty} {popularity}"


def install_from_marketplace(
    hook_id: str,
    config_path: Optional[str] = None,
) -> bool:
    """从市场安装 hook 到配置文件。

    Args:
        hook_id: 要安装的 hook ID
        config_path: 配置文件路径

    Returns:
        是否安装成功
    """
    # 查找 hook
    hooks = _build_hook_objects()
    target_hook = None
    for h in hooks:
        if h.hook_id == hook_id:
            target_hook = h
            break

    if target_hook is None:
        console.print(f"[red]未找到 hook: {hook_id}[/red]")
        console.print("使用 [cyan]swifthook marketplace search <关键词>[/cyan] 搜索可用的 hooks")
        return False

    # 加载现有配置
    try:
        config = load_config(config_path)
    except ConfigError:
        # 配置文件不存在，创建新的
        config = PreCommitConfig()

    # 检查是否已存在
    from .config import find_hook_by_id
    existing = find_hook_by_id(config, hook_id)
    if existing:
        console.print(f"[yellow]Hook '{hook_id}' 已存在于配置文件中。[/yellow]")
        return False

    # 查找或创建对应的 repo
    repo_found = False
    for repo in config.repos:
        if repo.repo == target_hook.repo:
            # 添加 hook 到现有 repo
            new_hook = HookConfig(
                id=target_hook.hook_id,
                name=target_hook.name,
                language=target_hook.language,
                files=target_hook.files,
                args=target_hook.args,
            )
            repo.hooks.append(new_hook)
            repo_found = True
            break

    if not repo_found:
        # 创建新的 repo
        new_hook = HookConfig(
            id=target_hook.hook_id,
            name=target_hook.name,
            language=target_hook.language,
            files=target_hook.files,
            args=target_hook.args,
        )
        new_repo = RepoConfig(
            repo=target_hook.repo,
            rev=target_hook.rev,
            hooks=[new_hook],
        )
        config.repos.append(new_repo)

    # 保存配置
    _save_config(config, config_path)
    console.print(f"[green]Hook '{target_hook.name}' ({hook_id}) 已添加到配置文件。[/green]")
    return True


def _save_config(config: PreCommitConfig, config_path: Optional[str] = None) -> None:
    """将配置保存到 YAML 文件。

    Args:
        config: 配置对象
        config_path: 配置文件路径

    Raises:
        ConfigError: 保存失败
    """
    if config_path is None:
        config_path = get_config_path()

    abs_path = resolve_path(config_path)

    # 构建 YAML 数据结构
    data: dict[str, object] = {}

    if config.minimum_pre_commit_version:
        data["minimum_pre_commit_version"] = config.minimum_pre_commit_version

    if config.fail_fast:
        data["fail_fast"] = config.fail_fast

    if config.files:
        data["files"] = config.files

    if config.exclude:
        data["exclude"] = config.exclude

    repos_data: list[dict[str, object]] = []
    for repo in config.repos:
        repo_dict: dict[str, object] = {"repo": repo.repo}
        if repo.rev:
            repo_dict["rev"] = repo.rev

        hooks_data: list[dict[str, object]] = []
        for hook in repo.hooks:
            hook_dict: dict[str, object] = {"id": hook.id}
            if hook.name and hook.name != hook.id:
                hook_dict["name"] = hook.name
            if hook.entry:
                hook_dict["entry"] = hook.entry
            if hook.language != "system":
                hook_dict["language"] = hook.language
            if hook.files:
                hook_dict["files"] = hook.files
            if hook.exclude:
                hook_dict["exclude"] = hook.exclude
            if hook.args:
                hook_dict["args"] = hook.args
            if not hook.pass_filenames:
                hook_dict["pass_filenames"] = hook.pass_filenames
            hooks_data.append(hook_dict)

        repo_dict["hooks"] = hooks_data
        repos_data.append(repo_dict)

    data["repos"] = repos_data

    try:
        import yaml
        with open(abs_path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
    except OSError as e:
        raise ConfigError(f"保存配置文件失败: {e}")
