"""示例：LLM-as-judge 忠实度打分（规则裁判 vs 真实模型裁判）。

默认用规则裁判离线运行；设置环境变量后切换为真实 OpenAI 兼容模型（如 DeepSeek）：

    LLMEVAL_JUDGE_PROVIDER=openai
    LLMEVAL_JUDGE_BASE_URL=https://api.deepseek.com
    LLMEVAL_JUDGE_MODEL=deepseek-chat
    LLMEVAL_JUDGE_API_KEY=<你的密钥>

运行： python examples/llm_judge.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from llm_eval.core.judge import LLMJudge, RuleJudge, build_judge  # noqa: E402
from llm_eval.demo import build_demo_dataset  # noqa: E402


def main() -> None:
    dataset = build_demo_dataset()
    rule = RuleJudge()
    judge = build_judge()
    is_llm = isinstance(judge, LLMJudge)
    print(f"裁判类型：{'LLM-as-judge（真实模型）' if is_llm else '规则裁判（离线）'}")
    print(f"样本数：{len(dataset.cases)}（示例数据）\n")

    for case in dataset.cases:
        rule_score = rule.faithfulness(case)
        llm_score = judge.faithfulness(case)
        print(f"[{case.case_id}] 问题：{case.question}")
        print(f"     答案：{case.answer}")
        print(f"     规则忠实度：{rule_score:.2f}  |  {'LLM' if is_llm else '规则'}忠实度：{llm_score:.2f}")

    if not is_llm:
        print("\n提示：当前为离线规则裁判；按文件头部设置环境变量即可切换真实 LLM 裁判。")


if __name__ == "__main__":
    main()
