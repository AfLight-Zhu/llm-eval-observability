"""公共 fixture：全部离线，无真实 LLM/网络调用。"""

import pytest

from llm_eval.core.dataset import Dataset
from llm_eval.core.runner import EvalRunner
from llm_eval.demo import ALL_METRICS, DEMO_CASES, build_demo_trace
from llm_eval.models import EvalCase, Trace
from llm_eval.report.builder import ReportBuilder
from llm_eval.tracing.analyzer import TraceAnalyzer


@pytest.fixture
def dataset() -> Dataset:
    return Dataset("demo-faq-eval", DEMO_CASES)


@pytest.fixture
def runner() -> EvalRunner:
    return EvalRunner(ALL_METRICS, k=5, metadata={"note": "示例数据（demo）"})


@pytest.fixture
def trace() -> Trace:
    return build_demo_trace()


@pytest.fixture
def analyzer() -> TraceAnalyzer:
    return TraceAnalyzer(slow_span_ms=1000.0)


@pytest.fixture
def builder() -> ReportBuilder:
    return ReportBuilder()


@pytest.fixture
def single_case() -> EvalCase:
    return EvalCase(
        case_id="t1", question="密码怎么重置", answer="点击忘记密码重置密码",
        contexts=["点击忘记密码可以重置密码"], relevant_ids=["d1"],
        retrieved_ids=["d1", "d2"],
    )
