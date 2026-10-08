"""评测运行器：对数据集逐样本计算指定指标，汇总为 EvalReport。"""

from __future__ import annotations

from llm_eval.core.dataset import Dataset
from llm_eval.metrics.base import get_metric
from llm_eval.models import EvalReport, MetricResult


class EvalRunner:
    """把指标列表作用到数据集上，输出可序列化的报告。"""

    def __init__(self, metrics: list[str], k: int = 5, metadata: dict | None = None) -> None:
        if not metrics:
            raise ValueError("至少指定一个指标")
        self.metrics = list(metrics)
        self.k = k
        self.metadata = metadata or {}

    def run(self, dataset: Dataset) -> EvalReport:
        # 先验证所有指标名存在，避免跑一半才失败
        metric_impls = {name: get_metric(name) for name in self.metrics}

        per_case: dict[str, list[MetricResult]] = {}
        totals: dict[str, float] = {name: 0.0 for name in self.metrics}

        for case in dataset.cases:
            results: list[MetricResult] = []
            for name, impl in metric_impls.items():
                result = impl.evaluate(case, k=self.k)
                results.append(result)
                totals[name] += result.score
            per_case[case.case_id] = results

        n = len(dataset)
        avg = {name: round(total / n, 4) for name, total in totals.items()}
        meta = {"note": "示例数据（demo）评测结果", "k": self.k, **self.metadata}
        return EvalReport(
            dataset_name=dataset.name,
            case_count=n,
            metrics=avg,
            per_case=per_case,
            metadata=meta,
        )
