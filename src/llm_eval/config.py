"""集中配置：从环境变量读取，fail fast。

默认 judge（评判器）为规则式 rule，完全离线；接入真实 LLM-as-judge 时，
设置 LLMEVAL_JUDGE_PROVIDER=openai 后必须提供 LLMEVAL_JUDGE_API_KEY。
"""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from llm_eval.errors import ConfigError


class Settings(BaseSettings):
    """应用配置，环境变量前缀 LLMEVAL_。"""

    model_config = SettingsConfigDict(
        env_prefix="LLMEVAL_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    judge_provider: str = Field(default="rule", description="评判器：rule（离线）或 openai")
    judge_model: str = Field(default="rule-v1", description="评判模型名")
    judge_api_key: str = Field(default="", description="API Key，仅占位，禁止硬编码真实值")
    judge_base_url: str = Field(
        default="https://api.deepseek.com", description="OpenAI 兼容网关地址（judge_provider=openai 时生效）"
    )

    # 评测参数
    hit_k: int = Field(default=5, ge=1, description="命中率/MRR 考察的 top-k 截断")
    faithfulness_threshold: float = Field(default=0.5, ge=0.0, le=1.0,
                                          description="忠实度判定阈值")
    slow_span_ms: float = Field(default=1000.0, ge=0.0, description="超过该延迟视为慢 span")

    # 报告输出
    report_dir: str = Field(default="reports", description="报告输出目录")

    @field_validator("judge_provider")
    @classmethod
    def _check_provider(cls, value: str) -> str:
        provider = value.strip().lower()
        if provider not in {"rule", "openai"}:
            raise ConfigError(f"不支持的 judge provider: {value}，可选 rule / openai")
        return provider

    def require_real_judge_ready(self) -> None:
        if self.judge_provider == "openai" and not self.judge_api_key.strip():
            raise ConfigError("LLMEVAL_JUDGE_PROVIDER=openai 时必须设置 LLMEVAL_JUDGE_API_KEY")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()
    settings.require_real_judge_ready()
    return settings
