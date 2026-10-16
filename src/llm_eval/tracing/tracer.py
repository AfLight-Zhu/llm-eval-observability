"""Tracer：用上下文管理器采集 span（阶段、延迟、token、状态）。

设计要点：
  * 每个 RAG 阶段（检索、重排、LLM 调用、解析）是一个 span；
  * span 记录 start/end 相对时间、父子关系、token 用量与状态；
  * TraceAnalyzer 据此定位"哪一环最慢/出错"。
"""

from __future__ import annotations

import time
import uuid
from contextlib import contextmanager

from llm_eval.errors import TraceError
from llm_eval.models import Span, Trace


class Tracer:
    """采集一条 Trace 中的多个 span。"""

    def __init__(self, trace_id: str | None = None, name: str = "rag-pipeline") -> None:
        self.trace_id = trace_id or uuid.uuid4().hex[:12]
        self.name = name
        self._spans: list[Span] = []
        self._start = time.perf_counter()

    def _elapsed_ms(self) -> float:
        return (time.perf_counter() - self._start) * 1000.0

    @contextmanager
    def span(
        self,
        name: str,
        span_id: str | None = None,
        parent_id: str | None = None,
        tokens_in: int = 0,
        tokens_out: int = 0,
        attributes: dict | None = None,
    ):
        """上下文管理器：自动记录阶段耗时与异常状态。

        用法：
            with tracer.span("retrieval", tokens_in=128) as sp:
                ...  # sp 可用于临时的属性记录
        """
        sid = span_id or uuid.uuid4().hex[:8]
        start_ms = self._elapsed_ms()
        state = {"status": "ok", "error": None}
        try:
            yield state
        except Exception as exc:  # noqa: BLE001 - 记录后原样抛出
            state["status"] = "error"
            state["error"] = str(exc)
            raise
        finally:
            end_ms = self._elapsed_ms()
            attrs = dict(attributes or {})
            if state["error"]:
                attrs["error"] = state["error"]
            self._spans.append(
                Span(
                    span_id=sid,
                    name=name,
                    start_ms=round(start_ms, 3),
                    end_ms=round(max(end_ms, start_ms), 3),
                    parent_id=parent_id,
                    tokens_in=tokens_in,
                    tokens_out=tokens_out,
                    status=state["status"],
                    attributes=attrs,
                )
            )

    def finish(self) -> Trace:
        if not self._spans:
            raise TraceError("Trace 中没有任何 span")
        return Trace(trace_id=self.trace_id, name=self.name, spans=list(self._spans))

    @classmethod
    def from_spans(cls, trace_id: str, spans: list[Span], name: str = "rag-pipeline") -> Trace:
        """从已有 span 列表构造 Trace，便于离线构造演示数据。"""
        if not spans:
            raise TraceError("span 列表不能为空")
        return Trace(trace_id=trace_id, name=name, spans=list(spans))
