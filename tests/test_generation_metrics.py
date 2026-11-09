"""生成指标测试：忠实度与答案相关性的简化算法。"""

from llm_eval.metrics.generation import AnswerRelevance, Faithfulness
from llm_eval.models import EvalCase


def test_faithfulness_supported():
    case = EvalCase(
        case_id="c", question="q", answer="通过邮箱验证重置密码",
        contexts=["通过邮箱验证重置密码"],
    )
    assert Faithfulness().evaluate(case).score == 1.0


def test_faithfulness_hallucination():
    case = EvalCase(
        case_id="c", question="q", answer="联系人工客服并且拨打热线电话",
        contexts=["重置密码"],
    )
    assert Faithfulness().evaluate(case).score < 0.3


def test_faithfulness_empty_answer():
    case = EvalCase(case_id="c", question="q", answer="", contexts=["context"])
    assert Faithfulness().evaluate(case).score == 0.0


def test_answer_relevance_high():
    case = EvalCase(case_id="c", question="如何重置密码", answer="重置密码的方法")
    assert AnswerRelevance().evaluate(case).score > 0.2


def test_answer_relevance_off_topic():
    case = EvalCase(case_id="c", question="如何重置密码", answer="今天天气很好适合出游")
    assert AnswerRelevance().evaluate(case).score < 0.2
