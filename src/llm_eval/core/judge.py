"""评判器抽象：默认规则式（离线），可扩展为 LLM-as-judge。

设计重点——无人工标注时如何评测：
  * rule：用字符串/token 逻辑做客观指标（命中率、MRR、token 级忠实度），
    优点是可复现、零成本；缺点是无法理解同义改写。
  * llm（预留）：把 question/context/answer 交给 LLM 打 0/1 分，
    能捕捉语义，但需要 mock 以保证测试离线。本项目的 Judge 协议即为扩展点。
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from llm_eval.models import EvalCase


@runtime_checkable
class Judge(Protocol):
    def faithfulness(self, case: EvalCase) -> float:
        """返回 [0,1] 的忠实度判定。"""
        ...


class RuleJudge:
    """规则式评判器（占位实现）：用 token 覆盖率近似忠实度。"""

    def faithfulness(self, case: EvalCase) -> float:
        if not case.contexts or not case.answer:
            return 0.0
        text = "".join(case.contexts)
        words = {c for c in case.answer if "\u4e00" <= c <= "\u9fff"}
        if not words:
            return 0.0
        return round(sum(1 for c in words if c in text) / len(words), 4)
