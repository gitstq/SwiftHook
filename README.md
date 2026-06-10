# SwiftHook

> 轻量级终端 Git Hooks 智能管理引擎

SwiftHook 是一个兼容 `.pre-commit-config.yaml` 的 Git hooks 管理工具，提供并行安装/执行、AI 推荐 hooks、性能分析仪表盘、社区 hooks 市场等功能。

## 特性

- 并行执行 hooks，提升速度
- AI 智能推荐适合项目的 hooks
- 性能分析与统计仪表盘
- 社区 hooks 市场
- 兼容 `.pre-commit-config.yaml` 格式
- 纯 Python 实现，轻量无 Rust 依赖

## 安装

```bash
pip install -e .
```

## 快速开始

```bash
# 初始化配置
swifthook init

# 安装 hooks
swifthook install

# 运行 hooks
swifthook run

# AI 推荐
swifthook recommend

# 性能统计
swifthook stats
```

## 许可证

MIT License
