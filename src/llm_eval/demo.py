"""演示数据装配：RAG 评测样本 + Trace 示例（全部为示例/demo 数据）。"""

from __future__ import annotations

from llm_eval.core.dataset import Dataset
from llm_eval.core.runner import EvalRunner
from llm_eval.models import EvalCase, Span, Trace
from llm_eval.tracing.tracer import Tracer

ALL_METRICS = ["hit_rate", "mrr", "faithfulness", "answer_relevance"]

# 示例数据集：3 条样本，含检索相关性与生成答案。
DEMO_CASES: list[EvalCase] = [
    EvalCase(
        case_id="q1",
        question="如何重置密码？",
        answer="在设置页面点击忘记密码，通过邮箱验证后即可重置密码。",
        contexts=["账号与安全问题：在设置页面点击忘记密码，通过邮箱验证后可以重置密码。"],
        relevant_ids=["doc-1", "doc-2"],
        retrieved_ids=["doc-1", "doc-9", "doc-3"],
    ),
    EvalCase(
        case_id="q2",
        question="退货政策是怎样的？",
        answer="七天无理由退货，需保持商品完好。",
        contexts=["售后政策：支持七天无理由退货，商品需保持完好。"],
        relevant_ids=["doc-5"],
        retrieved_ids=["doc-8", "doc-5"],
    ),
    EvalCase(
        case_id="q3",
        question="发票怎么申请？",
        answer="可以联系客服申请电子发票。",
        contexts=["支付说明：订单完成后可在个人中心下载凭证。"],
        relevant_ids=["doc-7"],
        retrieved_ids=["doc-2", "doc-4"],
    ),
]


def build_demo_dataset() -> Dataset:
    return Dataset("demo-faq-eval", DEMO_CASES)


def build_demo_runner() -> EvalRunner:
    return EvalRunner(ALL_METRICS, k=5, metadata={"dataset": "示例数据（demo）"})


def build_demo_trace() -> Trace:
    """构造一条含慢 span 与错误 span 的示例 RAG 链路。"""
    spans = [
        Span(span_id="s1", name="embed_query", start_ms=0, end_ms=45, tokens_in=12),
        Span(span_id="s2", name="retrieval", start_ms=45, end_ms=180, parent_id="s1",
             tokens_in=12, attributes={"top_k": 5}),
        Span(span_id="s3", name="rerank", start_ms=180, end_ms=1450, parent_id="s1",
             attributes={"model": "rule"}),
        Span(span_id="s4", name="llm_generate", start_ms=1450, end_ms=3200, parent_id="s1",
             tokens_in=320, tokens_out=96),
        Span(span_id="s5", name="parse_output", start_ms=3200, end_ms=3210, parent_id="s1",
             status="error", attributes={"error": "JSON 解析失败"}),
    ]
    return Tracer.from_spans("demo-trace-001", spans, name="rag-faq-pipeline")
