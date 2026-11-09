"""Trace 埋点与瓶颈分析测试。"""

import pytest

from llm_eval.errors import TraceError
from llm_eval.models import Span
from llm_eval.tracing.tracer import Tracer


def test_span_latency_property():
    span = Span(span_id="s", name="n", start_ms=10, end_ms=35)
    assert span.latency_ms == 25.0


def test_span_time_order_validation():
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        Span(span_id="s", name="n", start_ms=50, end_ms=20)


def test_tracer_context_manager_records_spans():
    tracer = Tracer(trace_id="t", name="test")
    with tracer.span("step1", span_id="a", tokens_in=10):
        pass
    with tracer.span("step2", span_id="b", parent_id="a", tokens_out=5):
        pass
    trace = tracer.finish()
    assert len(trace.spans) == 2
    assert trace.span_map()["b"].parent_id == "a"


def test_tracer_records_error_status():
    tracer = Tracer(trace_id="t")
    try:
        with tracer.span("bad", span_id="x"):
            raise ValueError("boom")
    except ValueError:
        pass
    trace = tracer.finish()
    assert trace.spans[0].status == "error"
    assert "boom" in trace.spans[0].attributes["error"]


def test_tracer_empty_finish_raises():
    with pytest.raises(TraceError):
        Tracer(trace_id="t").finish()


def test_analyzer_finds_slowest_and_errors(trace, analyzer):
    diagnosis = analyzer.diagnose(trace)
    assert diagnosis["slowest"][0]["name"] == "llm_generate"
    assert diagnosis["errors"][0]["name"] == "parse_output"
    assert diagnosis["tokens"]["tokens_in"] == 344
    assert any("慢 span" in s for s in diagnosis["suggestions"])


def test_analyzer_total_latency(trace, analyzer):
    assert analyzer.total_latency_ms(trace) == 3210.0
