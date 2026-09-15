"""核心数据模型：评测样本、指标结果、Trace/Span、评测报告。"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, field_validator


class EvalCase(BaseModel):
    """一条 RAG 评测样本。

    relevant_ids：人工/规则标注的相关文档 id（ground truth）。
    retrieved_ids：检索系统实际召回的文档 id（按顺序，top-k）。
    contexts：实际注入给 LLM 的文档文本（用于忠实度判定）。
    answer：被测系统生成的答案。
    question：用户问题（用于答案相关性）。
    """

    case_id: str = Field(min_length=1)
    question: str = Field(min_length=1)
    answer: str = Field(default="")
    contexts: list[str] = Field(default_factory=list)
    relevant_ids: list[str] = Field(default_factory=list)
    retrieved_ids: list[str] = Field(default_factory=list)

    @field_validator("case_id", "question")
    @classmethod
    def _not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("字段不能为空白")
        return value


class MetricResult(BaseModel):
    """单个指标在单个样本上的结果。"""

    metric: str
    score: float = Field(ge=0.0, le=1.0, description="归一化到 [0,1] 的分值")
    detail: str = Field(default="", description="可解释的计算细节")


class EvalReport(BaseModel):
    """一份评测报告（可序列化为 JSON）。"""

    dataset_name: str
    case_count: int = Field(ge=0)
    metrics: dict[str, float] = Field(default_factory=dict, description="各指标均值")
    per_case: dict[str, list[MetricResult]] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict, description="示例/配置等元信息")


class Span(BaseModel):
    """Trace 中的一个操作单元（span）。"""

    span_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    start_ms: float = Field(ge=0.0, description="相对 trace 起点的开始毫秒")
    end_ms: float = Field(ge=0.0, description="相对 trace 起点的结束毫秒")
    parent_id: str | None = Field(default=None)
    tokens_in: int = Field(default=0, ge=0)
    tokens_out: int = Field(default=0, ge=0)
    status: str = Field(default="ok", description="ok / error")
    attributes: dict[str, Any] = Field(default_factory=dict)

    @property
    def latency_ms(self) -> float:
        return round(self.end_ms - self.start_ms, 3)

    @field_validator("end_ms")
    @classmethod
    def _check_time_order(cls, value: float, info: Any) -> float:
        start = info.data.get("start_ms")
        if start is not None and value < start:
            raise ValueError("end_ms 不能小于 start_ms")
        return value


class Trace(BaseModel):
    """一条完整链路，包含多个 span。"""

    trace_id: str = Field(min_length=1)
    name: str = Field(default="rag-pipeline")
    spans: list[Span] = Field(default_factory=list)

    def span_map(self) -> dict[str, Span]:
        return {s.span_id: s for s in self.spans}
