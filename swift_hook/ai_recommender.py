"""SwiftHook AI 推荐 Hooks 模块

基于项目文件扩展名检测语言/框架，使用内置规则引擎推荐适合的 hooks。
不调用任何外部 LLM API，完全本地运行。
"""

from dataclasses import dataclass
from typing import Optional

from rich.console import Console
from rich.table import Table

from .git import detect_project_languages, find_git_root, is_git_repo

console = Console()


@dataclass
class HookRecommendation:
    """Hook 推荐条目。"""
    hook_id: str
    name: str
    description: str
    repo: str
    rev: str = ""
    reason: str = ""
    category: str = "general"
    install_command: str = ""


# 语言到推荐 hooks 的映射规则库
# 每种语言推荐一组常用的 hooks
LANGUAGE_HOOK_RULES: dict[str, list[dict[str, str]]] = {
    "Python": [
        {
            "hook_id": "trailing-whitespace",
            "name": "行尾空白检测",
            "description": "检测并修复行尾多余空白字符",
            "repo": "https://github.com/pre-commit/pre-commit-hooks",
            "rev": "v4.5.0",
            "reason": "Python 项目基础代码质量检查",
            "category": "format",
        },
        {
            "hook_id": "end-of-file-fixer",
            "name": "文件末尾换行",
            "description": "确保文件末尾有换行符",
            "repo": "https://github.com/pre-commit/pre-commit-hooks",
            "rev": "v4.5.0",
            "reason": "Python 项目基础代码质量检查",
            "category": "format",
        },
        {
            "hook_id": "check-yaml",
            "name": "YAML 语法检查",
            "description": "检查 YAML 文件语法",
            "repo": "https://github.com/pre-commit/pre-commit-hooks",
            "rev": "v4.5.0",
            "reason": "Python 项目常用 YAML 配置文件",
            "category": "lint",
        },
        {
            "hook_id": "check-json",
            "name": "JSON 语法检查",
            "description": "检查 JSON 文件语法",
            "repo": "https://github.com/pre-commit/pre-commit-hooks",
            "rev": "v4.5.0",
            "reason": "Python 项目常用 JSON 配置文件",
            "category": "lint",
        },
        {
            "hook_id": "flake8",
            "name": "Flake8 代码检查",
            "description": "Python 代码风格和错误检查",
            "repo": "https://github.com/pycqa/flake8",
            "rev": "7.0.0",
            "reason": "Python 项目核心 Lint 工具",
            "category": "lint",
        },
        {
            "hook_id": "black",
            "name": "Black 代码格式化",
            "description": "Python 代码自动格式化",
            "repo": "https://github.com/psf/black",
            "rev": "24.1.0",
            "reason": "Python 项目主流格式化工具",
            "category": "format",
        },
        {
            "hook_id": "isort",
            "name": "Import 排序",
            "description": "Python import 语句自动排序",
            "repo": "https://github.com/pycqa/isort",
            "rev": "5.13.2",
            "reason": "Python 项目 import 管理工具",
            "category": "format",
        },
        {
            "hook_id": "docformatter",
            "name": "Docstring 格式化",
            "description": "Python docstring 格式化工具",
            "repo": "https://github.com/pycqa/docformatter",
            "rev": "v1.7.5",
            "reason": "Python 项目文档规范工具",
            "category": "format",
        },
    ],
    "JavaScript": [
        {
            "hook_id": "trailing-whitespace",
            "name": "行尾空白检测",
            "description": "检测并修复行尾多余空白字符",
            "repo": "https://github.com/pre-commit/pre-commit-hooks",
            "rev": "v4.5.0",
            "reason": "通用代码质量检查",
            "category": "format",
        },
        {
            "hook_id": "eslint",
            "name": "ESLint 代码检查",
            "description": "JavaScript/TypeScript 代码检查",
            "repo": "https://github.com/pre-commit/mirrors-eslint",
            "rev": "v8.56.0",
            "reason": "JavaScript 项目核心 Lint 工具",
            "category": "lint",
        },
        {
            "hook_id": "prettier",
            "name": "Prettier 格式化",
            "description": "代码自动格式化工具",
            "repo": "https://github.com/pre-commit/mirrors-prettier",
            "rev": "v4.0.0",
            "reason": "JavaScript 项目主流格式化工具",
            "category": "format",
        },
        {
            "hook_id": "check-json",
            "name": "JSON 语法检查",
            "description": "检查 JSON 文件语法",
            "repo": "https://github.com/pre-commit/pre-commit-hooks",
            "rev": "v4.5.0",
            "reason": "JavaScript 项目大量使用 JSON",
            "category": "lint",
        },
    ],
    "TypeScript": [
        {
            "hook_id": "trailing-whitespace",
            "name": "行尾空白检测",
            "description": "检测并修复行尾多余空白字符",
            "repo": "https://github.com/pre-commit/pre-commit-hooks",
            "rev": "v4.5.0",
            "reason": "通用代码质量检查",
            "category": "format",
        },
        {
            "hook_id": "eslint",
            "name": "ESLint 代码检查",
            "description": "JavaScript/TypeScript 代码检查",
            "repo": "https://github.com/pre-commit/mirrors-eslint",
            "rev": "v8.56.0",
            "reason": "TypeScript 项目核心 Lint 工具",
            "category": "lint",
        },
        {
            "hook_id": "prettier",
            "name": "Prettier 格式化",
            "description": "代码自动格式化工具",
            "repo": "https://github.com/pre-commit/mirrors-prettier",
            "rev": "v4.0.0",
            "reason": "TypeScript 项目主流格式化工具",
            "category": "format",
        },
    ],
    "Go": [
        {
            "hook_id": "trailing-whitespace",
            "name": "行尾空白检测",
            "description": "检测并修复行尾多余空白字符",
            "repo": "https://github.com/pre-commit/pre-commit-hooks",
            "rev": "v4.5.0",
            "reason": "通用代码质量检查",
            "category": "format",
        },
        {
            "hook_id": "gofmt",
            "name": "Go 格式化",
            "description": "Go 代码格式化（go fmt）",
            "repo": "https://github.com/dnephin/pre-commit-golang",
            "rev": "v0.5.1",
            "reason": "Go 项目标准格式化工具",
            "category": "format",
        },
        {
            "hook_id": "go-vet",
            "name": "Go Vet 检查",
            "description": "Go 代码静态分析（go vet）",
            "repo": "https://github.com/dnephin/pre-commit-golang",
            "rev": "v0.5.1",
            "reason": "Go 项目标准静态分析工具",
            "category": "lint",
        },
        {
            "hook_id": "golangci-lint",
            "name": "GolangCI-Lint",
            "description": "Go 综合代码检查工具",
            "repo": "https://github.com/golangci/golangci-lint",
            "rev": "v1.55.2",
            "reason": "Go 项目综合 Lint 工具",
            "category": "lint",
        },
    ],
    "Rust": [
        {
            "hook_id": "trailing-whitespace",
            "name": "行尾空白检测",
            "description": "检测并修复行尾多余空白字符",
            "repo": "https://github.com/pre-commit/pre-commit-hooks",
            "rev": "v4.5.0",
            "reason": "通用代码质量检查",
            "category": "format",
        },
        {
            "hook_id": "rustfmt",
            "name": "Rust 格式化",
            "description": "Rust 代码格式化（rustfmt）",
            "repo": "https://github.com/doublify/pre-commit-rust",
            "rev": "v1.0",
            "reason": "Rust 项目标准格式化工具",
            "category": "format",
        },
        {
            "hook_id": "clippy",
            "name": "Clippy 检查",
            "description": "Rust 代码 Lint 工具（clippy）",
            "repo": "https://github.com/doublify/pre-commit-rust",
            "rev": "v1.0",
            "reason": "Rust 项目标准 Lint 工具",
            "category": "lint",
        },
        {
            "hook_id": "cargo-check",
            "name": "Cargo Check",
            "description": "Rust 编译检查（cargo check）",
            "repo": "https://github.com/doublify/pre-commit-rust",
            "rev": "v1.0",
            "reason": "Rust 项目编译检查",
            "category": "lint",
        },
    ],
    "Java": [
        {
            "hook_id": "trailing-whitespace",
            "name": "行尾空白检测",
            "description": "检测并修复行尾多余空白字符",
            "repo": "https://github.com/pre-commit/pre-commit-hooks",
            "rev": "v4.5.0",
            "reason": "通用代码质量检查",
            "category": "format",
        },
        {
            "hook_id": "check-yaml",
            "name": "YAML 语法检查",
            "description": "检查 YAML 文件语法",
            "repo": "https://github.com/pre-commit/pre-commit-hooks",
            "rev": "v4.5.0",
            "reason": "Java 项目常用 YAML 配置",
            "category": "lint",
        },
    ],
    "Ruby": [
        {
            "hook_id": "trailing-whitespace",
            "name": "行尾空白检测",
            "description": "检测并修复行尾多余空白字符",
            "repo": "https://github.com/pre-commit/pre-commit-hooks",
            "rev": "v4.5.0",
            "reason": "通用代码质量检查",
            "category": "format",
        },
        {
            "hook_id": "rubocop",
            "name": "RuboCop",
            "description": "Ruby 代码风格检查",
            "repo": "https://github.com/rubocop/rubocop",
            "rev": "v1.57.0",
            "reason": "Ruby 项目核心 Lint 工具",
            "category": "lint",
        },
    ],
}

# 通用推荐（适用于所有项目）
UNIVERSAL_HOOKS: list[dict[str, str]] = [
    {
        "hook_id": "check-merge-conflict",
        "name": "合并冲突检测",
        "description": "检测文件中残留的合并冲突标记",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "reason": "所有项目通用安全检查",
        "category": "safety",
    },
    {
        "hook_id": "check-added-large-files",
        "name": "大文件检测",
        "description": "防止意外提交大文件",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "reason": "所有项目通用安全检查",
        "category": "safety",
    },
    {
        "hook_id": "detect-private-key",
        "name": "私钥检测",
        "description": "防止意外提交私钥文件",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "reason": "所有项目通用安全检查",
        "category": "security",
    },
    {
        "hook_id": "check-byte-order-marker",
        "name": "BOM 检测",
        "description": "检测文件中的字节顺序标记",
        "repo": "https://github.com/pre-commit/pre-commit-hooks",
        "rev": "v4.5.0",
        "reason": "所有项目通用检查",
        "category": "general",
    },
]


def recommend_hooks(project_path: Optional[str] = None) -> list[HookRecommendation]:
    """基于项目语言分析推荐 hooks。

    Args:
        project_path: 项目路径（默认为当前目录）

    Returns:
        推荐的 hooks 列表
    """
    recommendations: list[HookRecommendation] = []

    # 检测项目语言
    try:
        if is_git_repo(project_path):
            git_root = find_git_root(project_path)
            languages = detect_project_languages(git_root)
        else:
            console.print("[yellow]不在 Git 仓库中，无法检测项目语言。[/yellow]")
            languages = {}
    except Exception as e:
        console.print(f"[yellow]语言检测失败: {e}[/yellow]")
        languages = {}

    if not languages:
        console.print("[yellow]未检测到项目语言，仅推荐通用 hooks。[/yellow]")
        # 只推荐通用 hooks
        for hook_data in UNIVERSAL_HOOKS:
            recommendations.append(HookRecommendation(
                hook_id=hook_data["hook_id"],
                name=hook_data["name"],
                description=hook_data["description"],
                repo=hook_data["repo"],
                rev=hook_data["rev"],
                reason=hook_data["reason"],
                category=hook_data["category"],
            ))
        return recommendations

    # 输出检测到的语言
    console.print("\n[bold]检测到的项目语言:[/bold]")
    for lang, ratio in languages.items():
        bar_len = int(ratio * 30)
        bar = "█" * bar_len + "░" * (30 - bar_len)
        console.print(f"  {lang:<20s} {bar} {ratio:.1%}")

    # 已添加的 hook ID 集合（避免重复）
    added_ids: set[str] = set()

    # 添加通用 hooks
    for hook_data in UNIVERSAL_HOOKS:
        if hook_data["hook_id"] not in added_ids:
            recommendations.append(HookRecommendation(
                hook_id=hook_data["hook_id"],
                name=hook_data["name"],
                description=hook_data["description"],
                repo=hook_data["repo"],
                rev=hook_data["rev"],
                reason=hook_data["reason"],
                category=hook_data["category"],
            ))
            added_ids.add(hook_data["hook_id"])

    # 根据语言占比排序，从高到低添加推荐
    for lang, ratio in sorted(languages.items(), key=lambda x: x[1], reverse=True):
        # 查找匹配的语言规则（支持模糊匹配）
        matched_rules = []
        for rule_lang, rules in LANGUAGE_HOOK_RULES.items():
            if rule_lang.lower() == lang.lower():
                matched_rules = rules
                break
            # 部分匹配（如 "JavaScript" 匹配 "JavaScript"）
            if rule_lang.lower() in lang.lower() or lang.lower() in rule_lang.lower():
                matched_rules = rules
                break

        for hook_data in matched_rules:
            if hook_data["hook_id"] not in added_ids:
                recommendations.append(HookRecommendation(
                    hook_id=hook_data["hook_id"],
                    name=hook_data["name"],
                    description=hook_data["description"],
                    repo=hook_data["repo"],
                    rev=hook_data["rev"],
                    reason=hook_data["reason"],
                    category=hook_data["category"],
                ))
                added_ids.add(hook_data["hook_id"])

    return recommendations


def display_recommendations(recommendations: list[HookRecommendation]) -> None:
    """以表格形式展示推荐结果。

    Args:
        recommendations: 推荐的 hooks 列表
    """
    if not recommendations:
        console.print("[yellow]没有可推荐的 hooks。[/yellow]")
        return

    console.print(f"\n[bold]共推荐 {len(recommendations)} 个 hooks:[/bold]\n")

    # 按类别分组
    categories: dict[str, list[HookRecommendation]] = {}
    for rec in recommendations:
        cat = rec.category
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(rec)

    category_names: dict[str, str] = {
        "format": "代码格式",
        "lint": "代码检查",
        "safety": "安全检查",
        "security": "安全防护",
        "general": "通用工具",
        "performance": "性能优化",
    }

    for category, recs in categories.items():
        cat_name = category_names.get(category, category)
        console.print(f"[bold cyan]--- {cat_name} ---[/bold cyan]")

        table = Table(show_header=True, header_style="bold magenta", padding=(0, 2))
        table.add_column("Hook ID", style="cyan", min_width=25)
        table.add_column("名称", style="green", min_width=20)
        table.add_column("描述", min_width=35)
        table.add_column("推荐原因", style="dim", min_width=30)

        for rec in recs:
            table.add_row(
                rec.hook_id,
                rec.name,
                rec.description,
                rec.reason,
            )

        console.print(table)
        console.print()

    # 输出安装提示
    console.print("[bold]安装方法:[/bold]")
    console.print("  1. 运行 [cyan]swifthook init[/cyan] 生成配置文件")
    console.print("  2. 将推荐的 hooks 添加到 .pre-commit-config.yaml")
    console.print("  3. 运行 [cyan]swifthook install[/cyan] 安装 hooks")
