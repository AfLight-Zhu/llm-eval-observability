# 快速开始

## 1. 环境要求

- Python 3.10+（开发验证版本：3.13）
- 无需任何外部服务：评测指标用规则式实现，报告本地生成

## 2. 安装依赖

```bash
cd llm-eval-observability
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 3. 配置（可选）

默认 rule 模式零配置，无需密钥。如需接入 LLM-as-judge：

```bash
cp .env.example .env
# 编辑 .env：设置 LLMEVAL_JUDGE_PROVIDER=openai 与 LLMEVAL_JUDGE_API_KEY
```

## 4. 运行演示

```bash
# 示例1：跑评测并导出 JSON + HTML 报告（输出到 reports/）
python examples/run_eval.py

# 示例2：Trace 链路瓶颈诊断
python examples/trace_diagnosis.py

# 导出示例数据集 JSON
python scripts/generate_demo_dataset.py
```

## 5. 验证测试

```bash
python -m pytest -q
# 预期：27 passed
```

查看报告：用浏览器打开 `reports/report.html`（内含指标条形图，数据为示例数据）。

## 自定义评测

```python
from llm_eval.core import Dataset, EvalRunner
from llm_eval.models import EvalCase

cases = [EvalCase(
    case_id="q1", question="如何重置密码", answer="点击忘记密码重置",
    contexts=["点击忘记密码可以重置密码"], relevant_ids=["d1"], retrieved_ids=["d1", "d2"],
)]
ds = Dataset("my-eval", cases)
report = EvalRunner(["hit_rate", "mrr", "faithfulness"], k=5).run(ds)
print(report.metrics)
```
