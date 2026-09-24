"""生成侧指标：忠实度（Faithfulness）与答案相关性（Answer Relevance）——简化实现。

设计重点：没有人工标注时如何自动化评测？
  * 忠实度：答案是"基于检索上下文"还是"幻觉编造"？
    简化做法：把答案切成句子/短语，统计其 token 能在 contexts 中找到的比例
    （token 级蕴含的近似）。参考 RAGAs 的 Faithfulness 定义（答案中的事实断言
    能被上下文支持的比例），此处用字符串匹配近似"断言是否被支持"，离线可跑。
  * 答案相关性：答案是否切题？
    简化做法：计算 question 与 answer 的 token Jaccard 相似度，作为相关性的弱代理。
    参考 RAGAs / DeepEval 的 AnswerRelevancy 思路，用词面重合近似语义相关。

局限（使用时应说明）：词面匹配无法捕捉同义改写，真实生产应接 LLM-as-judge；
本项目的 judge 抽象（core/judge.py）预留了该扩展点，默认用规则实现。
"""

from __future__ import annotations

import re

from llm_eval.metrics.base import register
from llm_eval.models import EvalCase, MetricResult

_TOKEN_RE = re.compile(r"[a-zA-Z0-9]+|[\u4e00-\u9fff]")


def _tokens(text: str) -> set[str]:
    """切词：英文/数字整词 + 中文单字，小写归一。"""
    text = text.lower()
    tokens = set(_TOKEN_RE.findall(text))
    # 中文再补 2-gram，提升短文本重合的区分度
    chinese = "".join(re.findall(r"[\u4e00-\u9fff]", text))
    for i in range(len(chinese) - 1):
        tokens.add(chinese[i : i + 2])
    return tokens


class Faithfulness:
    name = "faithfulness"

    def evaluate(self, case: EvalCase, **kwargs: object) -> MetricResult:
        answer_tokens = _tokens(case.answer)
        if not answer_tokens:
            return MetricResult(metric=self.name, score=0.0, detail="答案为空")

        context_text = " ".join(case.contexts)
        context_tokens = _tokens(context_text)
        if not context_tokens:
            return MetricResult(metric=self.name, score=0.0, detail="上下文为空，无法判定忠实度")

        supported = answer_tokens & context_tokens
        score = len(supported) / len(answer_tokens)
        return MetricResult(
            metric=self.name,
            score=round(min(score, 1.0), 4),
            detail=f"答案 token 中被上下文支持 {len(supported)}/{len(answer_tokens)}",
        )


class AnswerRelevance:
    name = "answer_relevance"

    def evaluate(self, case: EvalCase, **kwargs: object) -> MetricResult:
        q_tokens = _tokens(case.question)
        a_tokens = _tokens(case.answer)
        if not q_tokens or not a_tokens:
            return MetricResult(metric=self.name, score=0.0, detail="问题或答案为空")

        intersection = q_tokens & a_tokens
        union = q_tokens | a_tokens
        score = len(intersection) / len(union) if union else 0.0
        return MetricResult(
            metric=self.name,
            score=round(min(score, 1.0), 4),
            detail=f"问题/答案 token Jaccard 相似度={score:.3f}",
        )


register(Faithfulness())
register(AnswerRelevance())
