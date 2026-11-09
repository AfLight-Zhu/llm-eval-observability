"""数据集与运行器测试：JSON 往返、校验、指标注册、报告汇总。"""

import pytest

from llm_eval.core.dataset import Dataset
from llm_eval.core.runner import EvalRunner
from llm_eval.errors import DatasetError, MetricError
from llm_eval.metrics.base import get_metric, list_metrics
from llm_eval.models import EvalCase


def test_dataset_duplicate_id_rejected():
    case = EvalCase(case_id="x", question="q")
    with pytest.raises(DatasetError):
        Dataset("dup", [case, case])


def test_dataset_empty_rejected():
    with pytest.raises(DatasetError):
        Dataset("empty", [])


def test_dataset_json_roundtrip(tmp_path, dataset):
    path = tmp_path / "ds.json"
    dataset.to_json(path)
    loaded = Dataset.from_json(path)
    assert loaded.name == dataset.name
    assert len(loaded) == len(dataset)
    assert loaded.cases[0].question == dataset.cases[0].question


def test_runner_aggregates_metrics(runner, dataset):
    report = runner.run(dataset)
    assert report.case_count == 3
    assert set(report.metrics) == {"hit_rate", "mrr", "faithfulness", "answer_relevance"}
    assert all(0.0 <= v <= 1.0 for v in report.metrics.values())
    assert len(report.per_case) == 3


def test_runner_unknown_metric_fails(dataset):
    with pytest.raises(MetricError):
        EvalRunner(["not_exist"]).run(dataset)


def test_metric_registry_contains_four_metrics():
    names = list_metrics()
    for name in ["hit_rate", "mrr", "faithfulness", "answer_relevance"]:
        assert name in names
        assert get_metric(name).name == name
