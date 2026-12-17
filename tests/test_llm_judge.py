"""LLM-as-judge 测试：mock HTTP，离线运行。"""

from __future__ import annotations

import json
from typing import Any

import pytest

from llm_eval.config import Settings
from llm_eval.core.judge import LLMJudge, RuleJudge, build_judge, parse_score
from llm_eval.errors import ConfigError, MetricError
from llm_eval.models import EvalCase


class _FakeResp:
    def __init__(self, payload: dict[str, Any]) -> None:
        self._data = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._data

    def __enter__(self) -> _FakeResp:
        return self

    def __exit__(self, *exc: object) -> None:
        return None


def _case() -> EvalCase:
    return EvalCase(
        case_id="q1",
        question="如何重置密码？",
        answer="在设置页面点击忘记密码。",
        contexts=["在设置页面点击忘记密码，通过邮箱验证后可以重置密码。"],
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [("0.8", 0.8), ("1", 1.0), ("0", 0.0), ("评分：0.65 分", 0.65), ("0.33333", 0.3333)],
)
def test_parse_score_accepts_common_outputs(text: str, expected: float) -> None:
    assert parse_score(text) == expected


@pytest.mark.parametrize("text", ["", "无法判断", "3.5"])
def test_parse_score_rejects_invalid(text: str) -> None:
    with pytest.raises(MetricError):
        parse_score(text)


def test_llm_judge_calls_gateway_and_returns_score(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, Any] = {}

    def fake_urlopen(req: Any, timeout: float = 0) -> _FakeResp:
        captured["url"] = req.full_url
        captured["auth"] = req.get_header("Authorization")
        captured["body"] = json.loads(req.data.decode("utf-8"))
        return _FakeResp({"choices": [{"message": {"content": "0.9"}}]})

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    judge = LLMJudge(model="deepseek-chat", api_key="sk-test", base_url="https://api.deepseek.com/")
    score = judge.faithfulness(_case())

    assert score == 0.9
    assert captured["url"] == "https://api.deepseek.com/chat/completions"
    assert captured["auth"] == "Bearer sk-test"
    body = captured["body"]
    assert body["model"] == "deepseek-chat"
    assert body["temperature"] == 0.0
    prompt = body["messages"][0]["content"]
    assert "如何重置密码" in prompt
    assert "在设置页面点击忘记密码" in prompt


def test_llm_judge_gateway_failure_raises_metric_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(req: Any, timeout: float = 0) -> Any:
        raise OSError("network unreachable")

    monkeypatch.setattr("urllib.request.urlopen", boom)
    judge = LLMJudge(model="deepseek-chat", api_key="sk-test")
    with pytest.raises(MetricError):
        judge.faithfulness(_case())


def test_llm_judge_requires_key_and_model() -> None:
    with pytest.raises(ConfigError):
        LLMJudge(model="deepseek-chat", api_key="")
    with pytest.raises(ConfigError):
        LLMJudge(model=" ", api_key="sk-test")


def test_build_judge_selects_by_provider() -> None:
    assert isinstance(build_judge(Settings(judge_provider="rule")), RuleJudge)
    judge = build_judge(
        Settings(
            judge_provider="openai",
            judge_model="deepseek-chat",
            judge_base_url="https://api.deepseek.com",
            judge_api_key="sk-test",
        )
    )
    assert isinstance(judge, LLMJudge)
    assert judge.model == "deepseek-chat"
