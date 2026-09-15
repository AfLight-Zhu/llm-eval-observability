"""类型化异常体系。"""

from __future__ import annotations


class EvalError(Exception):
    """基类。"""

    code: str = "E_INTERNAL"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def __str__(self) -> str:
        return f"[{self.code}] {self.message}"


class ConfigError(EvalError):
    code = "E_CONFIG"


class DatasetError(EvalError):
    """评测数据集格式错误。"""

    code = "E_DATASET"


class MetricError(EvalError):
    """指标计算失败（如未知指标名）。"""

    code = "E_METRIC"


class TraceError(EvalError):
    """Trace 数据非法（如 span 时间倒挂）。"""

    code = "E_TRACE"


class ReportError(EvalError):
    """报告生成失败。"""

    code = "E_REPORT"
