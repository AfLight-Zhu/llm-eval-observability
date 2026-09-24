"""检索侧指标：命中率（Hit Rate）与 MRR。

定义（对齐 RAGAs / 业界通用做法）：
  * Hit Rate@k：在 top-k 召回中至少命中一个相关文档的比例。
    单样本取值为 0 或 1；数据集层面取均值即整体命中率。
  * Reciprocal Rank：1 / 第一个相关文档的排名；都没命中则为 0。
    MRR 是其在数据集上的均值，越靠前命中分越高。

这是"无人工逐条打分"也能算的自动化指标——只需文档 id 的相关性标注。
"""

from __future__ import annotations

from llm_eval.metrics.base import register
from llm_eval.models import EvalCase, MetricResult


class HitRate:
    name = "hit_rate"

    def evaluate(self, case: EvalCase, k: int = 5, **kwargs: object) -> MetricResult:
        top = case.retrieved_ids[:k]
        relevant = set(case.relevant_ids)
        hit = any(doc_id in relevant for doc_id in top)
        matched = [doc_id for doc_id in top if doc_id in relevant]
        return MetricResult(
            metric=self.name,
            score=1.0 if hit else 0.0,
            detail=f"top-{k} 命中={hit}，命中文档={matched}",
        )


class MeanReciprocalRank:
    name = "mrr"

    def evaluate(self, case: EvalCase, k: int = 5, **kwargs: object) -> MetricResult:
        relevant = set(case.relevant_ids)
        for rank, doc_id in enumerate(case.retrieved_ids[:k], start=1):
            if doc_id in relevant:
                return MetricResult(
                    metric=self.name,
                    score=1.0 / rank,
                    detail=f"首个相关文档排名={rank}",
                )
        return MetricResult(metric=self.name, score=0.0, detail=f"top-{k} 未命中相关文档")


register(HitRate())
register(MeanReciprocalRank())
