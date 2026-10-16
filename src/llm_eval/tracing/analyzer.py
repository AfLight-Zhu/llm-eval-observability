"""TraceAnalyzer：从 Trace 中定位瓶颈与错误环节。

设计重点——如何定位 RAG 链路中哪一环拖慢/答错：
  * 按 span 延迟降序排列，标出最慢环节；
  * 统计 token 总量与占比；
  * 找出 status=error 的 span（答错/异常的直接线索）；
  * 给出可读的诊断摘要。
"""

from __future__ import annotations

from llm_eval.models import Span, Trace


class TraceAnalyzer:
    """对一条 Trace 做延迟、token 与错误分析。"""

    def __init__(self, slow_span_ms: float = 1000.0) -> None:
        self.slow_span_ms = slow_span_ms

    def slowest_spans(self, trace: Trace, top_n: int = 3) -> list[Span]:
        return sorted(trace.spans, key=lambda s: s.latency_ms, reverse=True)[:top_n]

    def error_spans(self, trace: Trace) -> list[Span]:
        return [s for s in trace.spans if s.status == "error"]

    def total_tokens(self, trace: Trace) -> dict[str, int]:
        return {
            "tokens_in": sum(s.tokens_in for s in trace.spans),
            "tokens_out": sum(s.tokens_out for s in trace.spans),
        }

    def total_latency_ms(self, trace: Trace) -> float:
        return round(sum(s.latency_ms for s in trace.spans), 3)

    def diagnose(self, trace: Trace) -> dict:
        """输出结构化诊断：瓶颈、错误、token 与建议。"""
        slowest = self.slowest_spans(trace)
        errors = self.error_spans(trace)
        tokens = self.total_tokens(trace)
        slow_names = [s.name for s in slowest if s.latency_ms >= self.slow_span_ms]

        suggestions: list[str] = []
        if slow_names:
            suggestions.append(f"慢 span（≥{self.slow_span_ms}ms）：{'、'.join(slow_names)}，建议优化或加缓存")
        if errors:
            suggestions.append(f"异常 span：{'、'.join(s.name for s in errors)}，优先排查")
        if tokens["tokens_in"] > 0 and tokens["tokens_out"] > 0:
            suggestions.append("存在 LLM 调用，可考虑压缩 prompt 以降低成本与延迟")
        if not suggestions:
            suggestions.append("链路健康，无显著瓶颈或错误")

        return {
            "trace_id": trace.trace_id,
            "span_count": len(trace.spans),
            "total_latency_ms": self.total_latency_ms(trace),
            "slowest": [{"name": s.name, "latency_ms": s.latency_ms} for s in slowest],
            "errors": [{"name": s.name, "error": s.attributes.get("error", "")} for s in errors],
            "tokens": tokens,
            "suggestions": suggestions,
        }
