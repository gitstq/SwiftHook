<p align="center">
  <img src="assets/logo.jpg" alt="SwiftHook Logo" width="128" height="128" />
</p>

<h1 align="center">SwiftHook</h1>

<p align="center">
  <strong>轻量级终端 Git Hooks 智能管理引擎</strong>
</p>

<p align="center">
  <a href="https://github.com/gitstq/SwiftHook/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License" /></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.10%2B-blue.svg" alt="Python Version" /></a>
  <a href="https://github.com/gitstq/SwiftHook/pulls"><img src="https://img.shields.io/badge/PRs-Welcome-brightgreen.svg" alt="PRs Welcome" /></a>
</p>

<p align="center">
  <a href="https://github.com/gitstq/SwiftHook">GitHub 仓库</a> | <a href="#快速开始">快速开始</a> | <a href="#详细使用指南">使用指南</a> | <a href="#贡献指南">贡献指南</a>
</p>

---

## 🎉 项目介绍

**SwiftHook** 是一款现代化的 Git Hooks 智能管理工具，旨在让开发者在终端中高效管理 Git Hooks。它兼容 `.pre-commit-config.yaml` 配置格式，提供并行执行引擎、AI 智能推荐、社区 Hooks 市场、性能分析仪表盘等强大功能，帮助你轻松守护代码质量。

### 为什么选择 SwiftHook？

传统的 Git Hooks 管理工具（如 pre-commit）虽然功能强大，但配置繁琐、缺乏智能推荐、没有性能可视化。SwiftHook 从开发体验出发，融合 AI 能力与社区生态，让 Hooks 管理变得简单而高效。

> 💡 **一句话总结**：`swifthook init` → 自动检测项目 → AI 推荐 Hooks → 一键安装 → 享受代码质量守护！

---

## ✨ 核心特性

### 功能总览

| 特性 | SwiftHook | pre-commit | prek |
|:---|:---:|:---:|:---:|
| **并行 Hooks 执行引擎** | ✅ ThreadPoolExecutor | ✅ | ✅ |
| **兼容 .pre-commit-config.yaml** | ✅ | ✅ | ✅ |
| **AI 智能推荐 Hooks** | ✅ 8 种语言检测 | ❌ | ❌ |
| **社区 Hooks 市场** | ✅ 28 个内置 Hooks | ❌ | ❌ |
| **性能分析与统计** | ✅ JSON 持久化 | ❌ | ❌ |
| **TUI 仪表盘** | ✅ Rich 终端 UI | ❌ | ❌ |
| **零配置启动** | ✅ 一键初始化 | ❌ 需手动配置 | ❌ |
| **Rust 依赖** | ❌ 纯 Python | ❌ | ✅ |
| **安装复杂度** | ⭐ 低 | ⭐⭐ 中 | ⭐⭐⭐ 高 |

### 差异化亮点

| 亮点 | 说明 |
|:---|:---|
| 🧠 **AI 智能推荐** | 根据项目语言/框架自动推荐 Hooks，支持 Python、JS、TS、Go、Rust、Java、C#、Ruby 8 种语言检测 |
| 🏪 **社区市场** | 内置 28 个精选常用 Hooks，覆盖代码格式、Lint、安全、性能四大分类，一键安装 |
| 📊 **性能分析** | 可视化 Hooks 执行耗时，数据持久化到 `~/.swifthook/stats.json`，持续优化工作流 |
| 🖥️ **TUI 仪表盘** | 基于 Rich 的终端 UI，交互体验优秀，信息一目了然 |
| ⚡ **零配置启动** | `swifthook init` 即可生成推荐配置，无需手动搜索和编辑 YAML |

### 11 个 CLI 命令

| 命令 | 说明 |
|:---|:---|
| `swifthook init` | 初始化配置文件 |
| `swifthook install` | 安装 Git hooks |
| `swifthook uninstall` | 卸载 Git hooks |
| `swifthook run [hooks]` | 运行 hooks（支持 `--all-files`） |
| `swifthook recommend` | AI 推荐适合项目的 hooks |
| `swifthook marketplace list` | 浏览市场 hooks |
| `swifthook marketplace search <关键词>` | 搜索市场 hook |
| `swifthook marketplace install <hook-name>` | 安装市场 hook |
| `swifthook stats` | 性能统计 |
| `swifthook check` | 检查配置有效性 |
| `swifthook dashboard` | TUI 仪表盘 |
| `swifthook version` | 显示版本号 |

---

## 🚀 快速开始

### 环境要求

- **Python** >= 3.10
- **Git** >= 2.0
- **操作系统**：Linux / macOS / Windows

### 安装

```bash
# 从源码安装（开发模式）
git clone https://github.com/gitstq/SwiftHook.git
cd SwiftHook
pip install -e .
```

> 📦 依赖会自动安装：`click>=8.1`, `rich>=13.0`, `pyyaml>=6.0`

### 三步上手

```bash
# 1️⃣ 初始化 — 自动检测项目语言并生成推荐配置
swifthook init

# 2️⃣ 安装 — 将 hooks 注册到 .git/hooks/
swifthook install

# 3️⃣ 运行 — 并行执行所有配置的 hooks
swifthook run
```

就是这么简单！🎉

### AI 推荐体验

```bash
# AI 分析你的项目，推荐最适合的 hooks
swifthook recommend
```

SwiftHook 会自动扫描项目文件，检测使用的编程语言和框架，然后从社区市场中推荐最合适的 Hooks。

---

## 📖 详细使用指南

### `swifthook init` — 初始化配置文件

在项目根目录生成 `.swifthook.yaml` 配置文件。SwiftHook 会自动检测项目语言，生成推荐的 Hooks 配置。

```bash
# 基础用法
swifthook init

# 强制覆盖已有配置
swifthook init --force
```

生成的配置文件示例：

```yaml
repos:
  - repo: local
    hooks:
      - id: trailing-whitespace
        name: 检查行尾空白
        entry: python hooks_examples/trailing_whitespace.py
        language: script
        types: [text]
```

---

### `swifthook install` — 安装 Git Hooks

将 SwiftHook 注册为 Git Hook 脚本，安装到 `.git/hooks/` 目录。

```bash
# 安装所有 hooks
swifthook install

# 仅安装指定类型的 hooks
swifthook install --hook pre-commit
swifthook install --hook pre-push
```

安装后，每次 `git commit` 或 `git push` 时会自动运行配置的 Hooks。

---

### `swifthook uninstall` — 卸载 Git Hooks

移除已安装的 Git Hooks，恢复默认状态。

```bash
# 卸载所有 hooks
swifthook uninstall

# 仅卸载指定类型
swifthook uninstall --hook pre-commit
```

---

### `swifthook run [hooks]` — 运行 Hooks

手动触发 Hooks 执行，支持并行运行。

```bash
# 运行所有配置的 hooks
swifthook run

# 运行指定 hooks
swifthook run trailing-whitespace check-yaml

# 对所有文件运行（而非仅暂存文件）
swifthook run --all-files

# 指定文件运行
swifthook run --files src/main.py
```

---

### `swifthook recommend` — AI 推荐 Hooks

基于项目语言和框架检测，智能推荐最适合的 Hooks。

```bash
# 基础推荐
swifthook recommend

# 查看推荐详情
swifthook recommend --verbose
```

支持检测的语言：Python、JavaScript、TypeScript、Go、Rust、Java、C#、Ruby。

---

### `swifthook marketplace` — 社区 Hooks 市场

浏览、搜索和安装社区精选 Hooks。

```bash
# 列出所有市场 hooks
swifthook marketplace list

# 搜索 hooks
swifthook marketplace search "python"
swifthook marketplace search "lint"

# 安装指定 hook
swifthook marketplace install trailing-whitespace
swifthook marketplace install check-yaml
```

内置 28 个常用 Hooks，分为四大类：

| 分类 | 示例 Hooks |
|:---|:---|
| 🎨 代码格式 | trailing-whitespace, end-of-file-fixer, fix-encoding-pragma |
| 🔍 Lint | check-yaml, check-json, check-ast, check-merge-conflict |
| 🔒 安全 | detect-private-key, check-added-large-files, no-commit-to-branch |
| ⚡ 性能 | check-symlinks, check-case-conflict, check-docstring-first |

---

### `swifthook stats` — 性能统计

查看 Hooks 执行的性能数据，包括耗时、成功率等。

```bash
# 查看统计概览
swifthook stats

# 查看详细数据
swifthook stats --detail
```

统计数据持久化存储在 `~/.swifthook/stats.json`，支持历史趋势分析。

---

### `swifthook check` — 检查配置有效性

验证 `.swifthook.yaml` 配置文件是否正确。

```bash
# 检查配置
swifthook check
```

会检查配置语法、Hook 入口文件是否存在、语言设置是否正确等。

---

### `swifthook dashboard` — TUI 仪表盘

启动基于 Rich 的终端仪表盘，可视化展示项目 Hooks 状态。

```bash
# 启动仪表盘
swifthook dashboard
```

仪表盘展示：已安装 Hooks 列表、最近执行结果、性能趋势图等。

---

### `swifthook version` — 显示版本号

```bash
swifthook version
# 输出: SwiftHook v1.0.0
```

---

## 💡 设计思路与迭代规划

### 设计理念

SwiftHook 的核心设计理念是 **「智能化 + 社区化 + 可观测」**：

1. **智能化**：通过 AI 推荐减少手动配置成本，让新手也能快速上手
2. **社区化**：内置精选 Hooks 市场，避免重复造轮子
3. **可观测**：性能分析让开发者清楚了解 Hooks 的执行开销

### 项目结构

```
SwiftHook/
├── pyproject.toml
├── setup.py
├── LICENSE
├── .gitignore
├── Makefile
├── swift_hook/
│   ├── __init__.py
│   ├── cli.py          # Click CLI 入口
│   ├── config.py       # 配置文件解析
│   ├── runner.py       # 并行执行引擎
│   ├── installer.py    # Hooks 安装管理
│   ├── git.py          # Git 操作
│   ├── ai_recommender.py  # AI 推荐 hooks
│   ├── marketplace.py  # 社区 hooks 市场
│   ├── performance.py  # 性能分析
│   ├── tui.py          # TUI 仪表盘
│   ├── models.py       # 数据模型
│   └── utils.py        # 工具函数
├── tests/
│   ├── test_config.py
│   ├── test_runner.py
│   └── test_git.py
└── hooks_examples/
    ├── trailing_whitespace.py
    ├── check_yaml.py
    └── check_json.py
```

### 迭代规划

- [x] v1.0.0 — 核心功能：并行执行、AI 推荐、市场、性能分析、TUI 仪表盘
- [ ] v1.1.0 — 支持自定义 Hook 市场（第三方源）
- [ ] v1.2.0 — Hook 执行沙箱隔离（Docker 容器支持）
- [ ] v2.0.0 — 分布式 Hook 执行（CI/CD 集成）

---

## 📦 打包与部署指南

### 本地开发安装

```bash
git clone https://github.com/gitstq/SwiftHook.git
cd SwiftHook
pip install -e .
```

### 构建 Wheel 包

```bash
python -m build
```

生成的包位于 `dist/` 目录。

### 发布到 PyPI

```bash
# 上传到 TestPyPI（测试）
twine upload --repository testpypi dist/*

# 上传到 PyPI（正式）
twine upload dist/*
```

### 使用 Makefile

```bash
make install    # 安装
make test       # 运行测试
make lint       # 代码检查
make clean      # 清理构建产物
```

---

## 🤝 贡献指南

我们欢迎并感谢所有形式的贡献！无论是提交 Bug、改进文档还是贡献代码。

### 贡献流程

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'feat: add some amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 提交 **Pull Request**

### 开发环境

```bash
git clone https://github.com/gitstq/SwiftHook.git
cd SwiftHook
pip install -e ".[dev]"
pytest
```

### 代码规范

- 遵循 PEP 8 编码规范
- 编写单元测试覆盖新功能
- 保持 CLI 命令帮助文档的更新

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2024 SwiftHook Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq/SwiftHook">SwiftHook Contributors</a>
</p>

---
---

<p align="center">
  <img src="assets/logo.jpg" alt="SwiftHook Logo" width="128" height="128" />
</p>

<h1 align="center">SwiftHook</h1>

<p align="center">
  <strong>Lightweight Terminal Git Hooks Intelligent Management Engine</strong>
</p>

<p align="center">
  <a href="https://github.com/gitstq/SwiftHook/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License" /></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.10%2B-blue.svg" alt="Python Version" /></a>
  <a href="https://github.com/gitstq/SwiftHook/pulls"><img src="https://img.shields.io/badge/PRs-Welcome-brightgreen.svg" alt="PRs Welcome" /></a>
</p>

<p align="center">
  <a href="https://github.com/gitstq/SwiftHook">GitHub Repository</a> | <a href="#-quick-start">Quick Start</a> | <a href="#-detailed-usage-guide">Usage Guide</a> | <a href="#-contributing">Contributing</a>
</p>

---

## 🎉 Introduction

**SwiftHook** is a modern Git Hooks intelligent management tool designed to help developers efficiently manage Git Hooks from the terminal. It is compatible with the `.pre-commit-config.yaml` configuration format and provides powerful features including a parallel execution engine, AI-powered recommendations, a community Hooks marketplace, and a performance analysis dashboard to help you effortlessly guard your code quality.

### Why SwiftHook?

Traditional Git Hooks management tools (like pre-commit) are powerful but come with cumbersome configuration, lack intelligent recommendations, and offer no performance visualization. SwiftHook starts from the developer experience, integrating AI capabilities with community ecosystems to make Hooks management simple and efficient.

> 💡 **In a nutshell**: `swifthook init` → Auto-detect project → AI recommends Hooks → One-click install → Enjoy code quality guard!

---

## ✨ Core Features

### Feature Overview

| Feature | SwiftHook | pre-commit | prek |
|:---|:---:|:---:|:---:|
| **Parallel Hooks Execution Engine** | ✅ ThreadPoolExecutor | ✅ | ✅ |
| **Compatible with .pre-commit-config.yaml** | ✅ | ✅ | ✅ |
| **AI-Powered Hook Recommendations** | ✅ 8 language detections | ❌ | ❌ |
| **Community Hooks Marketplace** | ✅ 28 built-in Hooks | ❌ | ❌ |
| **Performance Analysis & Statistics** | ✅ JSON persistence | ❌ | ❌ |
| **TUI Dashboard** | ✅ Rich terminal UI | ❌ | ❌ |
| **Zero-Config Startup** | ✅ One-click init | ❌ Manual config needed | ❌ |
| **Rust Dependency** | ❌ Pure Python | ❌ | ✅ |
| **Installation Complexity** | ⭐ Low | ⭐⭐ Medium | ⭐⭐⭐ High |

### Differentiators

| Highlight | Description |
|:---|:---|
| 🧠 **AI Recommendations** | Auto-recommends Hooks based on project language/framework detection, supporting 8 languages: Python, JS, TS, Go, Rust, Java, C#, Ruby |
| 🏪 **Community Marketplace** | 28 curated built-in Hooks covering 4 categories: code formatting, linting, security, and performance — one-click install |
| 📊 **Performance Analysis** | Visualize Hook execution time with data persisted to `~/.swifthook/stats.json` for continuous workflow optimization |
| 🖥️ **TUI Dashboard** | Rich-based terminal UI with excellent interactive experience and information at a glance |
| ⚡ **Zero-Config Startup** | `swifthook init` generates recommended configuration instantly — no manual searching or YAML editing needed |

### 11 CLI Commands

| Command | Description |
|:---|:---|
| `swifthook init` | Initialize configuration file |
| `swifthook install` | Install Git hooks |
| `swifthook uninstall` | Uninstall Git hooks |
| `swifthook run [hooks]` | Run hooks (supports `--all-files`) |
| `swifthook recommend` | AI-recommended hooks for your project |
| `swifthook marketplace list` | Browse marketplace hooks |
| `swifthook marketplace search <keyword>` | Search marketplace hook |
| `swifthook marketplace install <hook-name>` | Install marketplace hook |
| `swifthook stats` | Performance statistics |
| `swifthook check` | Validate configuration |
| `swifthook dashboard` | TUI dashboard |
| `swifthook version` | Show version number |

---

## 🚀 Quick Start

### Requirements

- **Python** >= 3.10
- **Git** >= 2.0
- **OS**: Linux / macOS / Windows

### Installation

```bash
# Install from source (development mode)
git clone https://github.com/gitstq/SwiftHook.git
cd SwiftHook
pip install -e .
```

> 📦 Dependencies are auto-installed: `click>=8.1`, `rich>=13.0`, `pyyaml>=6.0`

### Three Steps to Get Started

```bash
# 1️⃣ Initialize — auto-detect project languages and generate recommended config
swifthook init

# 2️⃣ Install — register hooks in .git/hooks/
swifthook install

# 3️⃣ Run — execute all configured hooks in parallel
swifthook run
```

It's that simple! 🎉

### AI Recommendation Experience

```bash
# AI analyzes your project and recommends the best hooks
swifthook recommend
```

SwiftHook automatically scans your project files, detects the programming languages and frameworks in use, and recommends the most suitable Hooks from the community marketplace.

---

## 📖 Detailed Usage Guide

### `swifthook init` — Initialize Configuration

Generates a `.swifthook.yaml` configuration file in the project root. SwiftHook auto-detects project languages and generates recommended Hook configurations.

```bash
# Basic usage
swifthook init

# Force overwrite existing config
swifthook init --force
```

Example generated configuration:

```yaml
repos:
  - repo: local
    hooks:
      - id: trailing-whitespace
        name: Fix trailing whitespace
        entry: python hooks_examples/trailing_whitespace.py
        language: script
        types: [text]
```

---

### `swifthook install` — Install Git Hooks

Registers SwiftHook as a Git Hook script, installed to the `.git/hooks/` directory.

```bash
# Install all hooks
swifthook install

# Install only specific hook types
swifthook install --hook pre-commit
swifthook install --hook pre-push
```

After installation, configured Hooks will automatically run on every `git commit` or `git push`.

---

### `swifthook uninstall` — Uninstall Git Hooks

Removes installed Git Hooks and restores the default state.

```bash
# Uninstall all hooks
swifthook uninstall

# Uninstall only specific types
swifthook uninstall --hook pre-commit
```

---

### `swifthook run [hooks]` — Run Hooks

Manually trigger Hook execution with parallel support.

```bash
# Run all configured hooks
swifthook run

# Run specific hooks
swifthook run trailing-whitespace check-yaml

# Run on all files (not just staged files)
swifthook run --all-files

# Run on specific files
swifthook run --files src/main.py
```

---

### `swifthook recommend` — AI-Powered Hook Recommendations

Intelligently recommends the best Hooks based on project language and framework detection.

```bash
# Basic recommendation
swifthook recommend

# View detailed recommendations
swifthook recommend --verbose
```

Supported detection languages: Python, JavaScript, TypeScript, Go, Rust, Java, C#, Ruby.

---

### `swifthook marketplace` — Community Hooks Marketplace

Browse, search, and install community-curated Hooks.

```bash
# List all marketplace hooks
swifthook marketplace list

# Search hooks
swifthook marketplace search "python"
swifthook marketplace search "lint"

# Install a specific hook
swifthook marketplace install trailing-whitespace
swifthook marketplace install check-yaml
```

28 built-in commonly-used Hooks organized into four categories:

| Category | Example Hooks |
|:---|:---|
| 🎨 Code Formatting | trailing-whitespace, end-of-file-fixer, fix-encoding-pragma |
| 🔍 Linting | check-yaml, check-json, check-ast, check-merge-conflict |
| 🔒 Security | detect-private-key, check-added-large-files, no-commit-to-branch |
| ⚡ Performance | check-symlinks, check-case-conflict, check-docstring-first |

---

### `swifthook stats` — Performance Statistics

View Hook execution performance data including timing, success rates, and more.

```bash
# View statistics overview
swifthook stats

# View detailed data
swifthook stats --detail
```

Statistics data is persisted in `~/.swifthook/stats.json`, supporting historical trend analysis.

---

### `swifthook check` — Validate Configuration

Verifies that the `.swifthook.yaml` configuration file is correct.

```bash
# Check configuration
swifthook check
```

Checks configuration syntax, Hook entry file existence, language settings correctness, and more.

---

### `swifthook dashboard` — TUI Dashboard

Launches a Rich-based terminal dashboard to visually display project Hook status.

```bash
# Launch dashboard
swifthook dashboard
```

The dashboard displays: installed Hooks list, recent execution results, performance trend charts, and more.

---

### `swifthook version` — Show Version

```bash
swifthook version
# Output: SwiftHook v1.0.0
```

---

## 💡 Design Philosophy & Roadmap

### Design Philosophy

SwiftHook's core design philosophy is **"Intelligent + Community-Driven + Observable"**:

1. **Intelligent**: Reduce manual configuration costs through AI recommendations, making it easy for beginners to get started
2. **Community-Driven**: Built-in curated Hooks marketplace to avoid reinventing the wheel
3. **Observable**: Performance analysis gives developers clear insight into Hook execution overhead

### Project Structure

```
SwiftHook/
├── pyproject.toml
├── setup.py
├── LICENSE
├── .gitignore
├── Makefile
├── swift_hook/
│   ├── __init__.py
│   ├── cli.py          # Click CLI entry point
│   ├── config.py       # Configuration file parsing
│   ├── runner.py       # Parallel execution engine
│   ├── installer.py    # Hooks installation management
│   ├── git.py          # Git operations
│   ├── ai_recommender.py  # AI hook recommendations
│   ├── marketplace.py  # Community hooks marketplace
│   ├── performance.py  # Performance analysis
│   ├── tui.py          # TUI dashboard
│   ├── models.py       # Data models
│   └── utils.py        # Utility functions
├── tests/
│   ├── test_config.py
│   ├── test_runner.py
│   └── test_git.py
└── hooks_examples/
    ├── trailing_whitespace.py
    ├── check_yaml.py
    └── check_json.py
```

### Roadmap

- [x] v1.0.0 — Core features: parallel execution, AI recommendations, marketplace, performance analysis, TUI dashboard
- [ ] v1.1.0 — Custom Hook marketplace support (third-party sources)
- [ ] v1.2.0 — Hook execution sandbox isolation (Docker container support)
- [ ] v2.0.0 — Distributed Hook execution (CI/CD integration)

---

## 📦 Packaging & Deployment Guide

### Local Development Install

```bash
git clone https://github.com/gitstq/SwiftHook.git
cd SwiftHook
pip install -e .
```

### Build Wheel Package

```bash
python -m build
```

Generated packages are located in the `dist/` directory.

### Publish to PyPI

```bash
# Upload to TestPyPI (testing)
twine upload --repository testpypi dist/*

# Upload to PyPI (production)
twine upload dist/*
```

### Using Makefile

```bash
make install    # Install
make test       # Run tests
make lint       # Code linting
make clean      # Clean build artifacts
```

---

## 🤝 Contributing

We welcome and appreciate contributions of all forms — whether it's submitting bugs, improving documentation, or contributing code.

### Contribution Workflow

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'feat: add some amazing feature'`
4. Push the branch: `git push origin feature/amazing-feature`
5. Submit a **Pull Request**

### Development Setup

```bash
git clone https://github.com/gitstq/SwiftHook.git
cd SwiftHook
pip install -e ".[dev]"
pytest
```

### Code Standards

- Follow PEP 8 coding conventions
- Write unit tests to cover new features
- Keep CLI command help documentation up to date

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

```
MIT License

Copyright (c) 2024 SwiftHook Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq/SwiftHook">SwiftHook Contributors</a>
</p>
