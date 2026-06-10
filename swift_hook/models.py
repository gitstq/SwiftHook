"""SwiftHook 数据模型模块

定义 HookResult、HookStatus、RunResult 等核心数据结构，
供 runner.py 和 performance.py 共同使用，避免循环导入。
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class HookStatus(Enum):
    """Hook 执行状态枚举。"""
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    ERROR = "error"
    TIMEOUT = "timeout"


@dataclass
class HookResult:
    """单个 hook 的执行结果。"""
    hook_id: str
    hook_name: str
    status: HookStatus
    duration: float = 0.0
    output: str = ""
    error_output: str = ""
    files_checked: int = 0
    return_code: int = 0


@dataclass
class RunResult:
    """整体执行结果。"""
    results: list[HookResult] = field(default_factory=list)
    total_duration: float = 0.0
    passed_count: int = 0
    failed_count: int = 0
    skipped_count: int = 0
    error_count: int = 0

    @property
    def success(self) -> bool:
        """是否所有 hooks 都通过。"""
        return self.failed_count == 0 and self.error_count == 0
