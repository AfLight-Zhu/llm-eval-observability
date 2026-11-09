"""检索指标测试：命中率与 MRR 的定义与边界。"""

from llm_eval.metrics.retrieval import HitRate, MeanReciprocalRank
from llm_eval.models import EvalCase


def test_hit_rate_hit():
    case = EvalCase(case_id="c", question="q", relevant_ids=["d1"], retrieved_ids=["d9", "d1"])
    assert HitRate().evaluate(case, k=5).score == 1.0


def test_hit_rate_miss():
    case = EvalCase(case_id="c", question="q", relevant_ids=["d1"], retrieved_ids=["d9", "d2"])
    assert HitRate().evaluate(case, k=2).score == 0.0


def test_hit_rate_respects_k():
    case = EvalCase(case_id="c", question="q", relevant_ids=["d1"], retrieved_ids=["d9", "d1"])
    assert HitRate().evaluate(case, k=1).score == 0.0


def test_mrr_rank_one():
    case = EvalCase(case_id="c", question="q", relevant_ids=["d1"], retrieved_ids=["d1", "d2"])
    assert MeanReciprocalRank().evaluate(case, k=5).score == 1.0


def test_mrr_rank_two():
    case = EvalCase(case_id="c", question="q", relevant_ids=["d1"], retrieved_ids=["d9", "d1"])
    assert MeanReciprocalRank().evaluate(case, k=5).score == 0.5


def test_mrr_no_hit():
    case = EvalCase(case_id="c", question="q", relevant_ids=["d1"], retrieved_ids=["d9", "d2"])
    assert MeanReciprocalRank().evaluate(case, k=5).score == 0.0
