"""评判器抽象：默认规则式（离线），可扩展为 LLM-as-judge。

设计重点——无人工标注时如何评测：
  * rule：用字符串/token 逻辑做客观指标（命中率、MRR、token 级忠实度），
    优点是可复现、零成本；缺点是无法理解同义改写。
  * llm（预留）：把 question/context/answer 交给 LLM 打 0/1 分，
    能捕捉语义，但需要 mock 以保证测试离线。本项目的 Judge 协议即为扩展点。
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from typing import Protocol, runtime_checkable

from llm_eval.errors import ConfigError, MetricError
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


class LLMJudge:
    """LLM-as-judge：让真实模型判断答案是否被检索上下文支持（0~1 分）。

    适用：规则指标只能做词面重合判断，遇到同义改写会低估忠实度。
    成本：每个样本一次 LLM 调用；仅对抽样样本使用，或配合缓存。
    """

    def __init__(
        self,
        *,
        model: str,
        api_key: str,
        base_url: str = "https://api.deepseek.com",
        timeout_s: float = 60.0,
    ) -> None:
        if not api_key or not api_key.strip():
            raise ConfigError("LLMJudge 需要非空 api_key（LLMEVAL_JUDGE_API_KEY）")
        if not model or not model.strip():
            raise ConfigError("LLMJudge 需要非空 model（LLMEVAL_JUDGE_MODEL）")
        self.model = model.strip()
        self._api_key = api_key.strip()
        self._base_url = (base_url or "https://api.deepseek.com").rstrip("/")
        self._timeout_s = timeout_s

    def faithfulness(self, case: EvalCase) -> float:
        """返回 [0,1] 的忠实度：答案中的陈述是否有上下文依据。"""
        contexts = "\n\n".join(case.contexts) or "（无检索上下文）"
        prompt = (
            "你是严格的 RAG 评测裁判。请仅根据【检索上下文】判断【答案】是否忠实，"
            "即答案中的关键事实是否都能在上下文中找到依据（不要求逐字相同，同义表达也算支持）。\n"
            "只输出一个 0 到 1 之间的小数，不要输出其他文字：1=完全有依据，0=完全无依据，"
            "0.5=部分有依据或部分臆造。\n\n"
            f"【问题】\n{case.question}\n\n【检索上下文】\n{contexts}\n\n【答案】\n{case.answer}"
        )
        payload = json.dumps(
            {
                "model": self.model,
                "temperature": 0.0,
                "max_tokens": 16,
                "messages": [{"role": "user", "content": prompt}],
            },
            ensure_ascii=False,
        ).encode("utf-8")
        req = urllib.request.Request(
            f"{self._base_url}/chat/completions",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self._api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self._timeout_s) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            content = body["choices"][0]["message"]["content"]
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise MetricError(f"LLMJudge 请求失败: {exc}") from exc
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise MetricError(f"LLMJudge 响应格式非法: {exc}") from exc
        return parse_score(str(content))


def parse_score(text: str) -> float:
    """从模型输出中解析 [0,1] 分数；容忍多余文字，解析失败抛 MetricError。"""
    match = re.search(r"-?\d+(?:\.\d+)?", text.strip())
    if not match:
        raise MetricError(f"无法从裁判输出解析分数: {text[:80]!r}")
    score = float(match.group(0))
    if not 0.0 <= score <= 1.0:
        raise MetricError(f"裁判分数越界: {score}")
    return round(score, 4)


def build_judge(settings: object | None = None) -> Judge:
    """按配置构造评判器：rule（默认离线）或 openai（OpenAI 兼容模型，如 DeepSeek）。"""
    from llm_eval.config import get_settings

    if settings is None:
        settings = get_settings()
    provider = getattr(settings, "judge_provider", "rule")
    if provider == "rule":
        return RuleJudge()
    return LLMJudge(
        model=getattr(settings, "judge_model"),
        api_key=getattr(settings, "judge_api_key"),
        base_url=getattr(settings, "judge_base_url", "https://api.deepseek.com"),
    )
