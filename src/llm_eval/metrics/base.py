"""指标抽象与注册表：可插拔地新增指标。"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from llm_eval.errors import MetricError
from llm_eval.models import EvalCase, MetricResult


@runtime_checkable
class Metric(Protocol):
    """指标协议：对一个样本打分。"""

    name: str

    def evaluate(self, case: EvalCase, **kwargs: object) -> MetricResult:
        ...


_REGISTRY: dict[str, Metric] = {}


def register(metric: Metric) -> None:
    """注册一个指标实现。"""
    _REGISTRY[metric.name] = metric


def get_metric(name: str) -> Metric:
    if name not in _REGISTRY:
        raise MetricError(f"未知指标：{name}，可用指标：{list_metrics()}")
    return _REGISTRY[name]


def list_metrics() -> list[str]:
    return sorted(_REGISTRY)
