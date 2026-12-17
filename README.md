# llm-eval-observability（LLM 应用评测与可观测平台）

> 让 RAG / Agent 应用"可量化、可定位"——评测指标 + Trace 链路分析 + 可视化报告。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](pyproject.toml)
[![CI](https://img.shields.io/badge/CI-passing-brightgreen.svg)](.github/workflows/ci.yml)
[![Stars](https://img.shields.io/github/stars/zhuguanghui/llm-eval-observability?style=social)](https://github.com/)

为 RAG / Agent 应用提供一套工程化的评测与可观测能力：用自动化指标衡量检索与生成质量，
用 span/token/延迟埋点定位链路瓶颈，输出 JSON / HTML 报告。默认规则式实现，全程离线可跑。

- 📊 **RAG 评测指标**：命中率、MRR、忠实度、答案相关性，可插拔注册表。
- 🤖 **无标注自动评测**：token 级规则近似实现，零成本、可复现，预留 LLM-as-judge 扩展点。
- 🔍 **Trace 链路分析**：span/token/延迟埋点，定位"哪一环最慢/答错"。
- 📄 **可视化报告**：自包含 HTML（内联 SVG 条形图）+ 机器可读 JSON。
- 🧪 **离线可跑**：`pytest` 27 个用例全通过，无需任何 LLM/网络。

## 📸 截图预览

> 下图为**示意图（Schematic）**，非真实运行截图；所有指标数值与 Trace 数据均为**示例/demo 数据**。

![评测报告（示意图）](assets/screenshots/eval_report.svg)

![Trace 瓶颈诊断（示意图）](assets/screenshots/trace_diagnosis.svg)

## 🚀 快速开始

```bash
# 1. 进入项目并创建虚拟环境
cd llm-eval-observability
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. 安装依赖（默认 rule 模式，无需密钥）
pip install -r requirements.txt

# 3. 跑评测并导出 JSON + HTML 报告（输出到 reports/）
python examples/run_eval.py

# 4. Trace 链路瓶颈诊断
python examples/trace_diagnosis.py

# 5. 运行测试（预期 39 passed）
python -m pytest -q

# 6. 可选：LLM-as-judge（DeepSeek 做忠实度裁判，对比规则裁判）
export LLMEVAL_JUDGE_PROVIDER=openai LLMEVAL_JUDGE_BASE_URL=https://api.deepseek.com \
  LLMEVAL_JUDGE_MODEL=deepseek-chat LLMEVAL_JUDGE_API_KEY=sk-你的密钥
python examples/llm_judge.py
```

用浏览器打开 `reports/report.html` 查看指标条形图。详细步骤见 [docs/QUICKSTART.md](docs/QUICKSTART.md)。

## 🏗️ 架构

```mermaid
flowchart TD
    DS[评测数据集 JSON] --> D[Dataset 校验]
    D --> R[EvalRunner 评测运行器]
    R --> M[指标计算<br/>命中率/MRR/忠实度/相关性]
    M --> REP[EvalReport 汇总]
    REP --> J[JSON 报告]
    REP --> H[HTML 报告]
    APP[RAG 应用] --> T[Tracer.span 埋点]
    T --> TR[Trace span/token/延迟]
    TR --> A[TraceAnalyzer 瓶颈诊断]
```

分层为 `examples/scripts（入口） → core（数据集/运行器/评判器） → metrics/tracing/report（领域能力） → config/errors/models（基础设施）`。
详见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)。

## ✨ 核心特性

- **命中率与 MRR**：Hit Rate@k 衡量 top-k 是否命中相关文档，MRR 反映相关文档排名靠前程度——解决了"召回有没有、排得好不好"的量化问题。
- **忠实度与答案相关性（简化版）**：忠实度=答案 token 被上下文支持的比例，相关性=问题/答案 token 的 Jaccard 相似度——在没有人工逐条打分时给出可复现的质量信号。
- **可插拔指标注册表**：指标实现统一 `Metric` 协议并注册，新增指标不改运行器；运行前一次性校验，避免中途失败。
- **Trace 埋点与分析**：`Tracer.span()` 上下文管理器自动记录阶段耗时、token、父子关系与异常状态；`TraceAnalyzer` 给出瓶颈与错误诊断。
- **可视化报告**：HTML 报告内联 SVG 条形图，零前端依赖，浏览器直接打开，便于归档与团队评审。

## 🎯 设计难点与解法

### 难点一：没有人工标注时如何自动化评测

- **朴素做法为何不行**：人工逐条给答案质量打分成本高、不可扩展；纯看 LLM 自我打分又不可靠、难复现。
- **我的方案**：分层评测——客观检索指标（命中率/MRR）只需文档 id 相关性标注；生成质量用 token 级规则近似（忠实度=答案 token 被上下文支持比例，相关性=问题/答案 token Jaccard）。零成本、可复现、可单测。`core/judge.py` 定义 `Judge` 协议作为扩展点，可替换为 LLM-as-judge（需 mock 保证离线）。局限（无法捕捉同义改写）在文档中如实说明。

### 难点二：忠实度与命中率如何定义与计算

- **朴素做法为何不行**：仅凭"答案看起来对不对"主观判断，无法度量、无法回归。
- **我的方案**：对齐业界标准定义——Hit Rate@k = top-k 是否至少命中一个相关文档（0/1，数据集取均值）；MRR = 首个相关文档排名倒数；Faithfulness 参考 RAGAs 的"答案断言能被上下文支持的比例"，本实现用 token 覆盖率近似。每个指标都有单测覆盖命中/未命中/截断/边界。

### 难点三：Trace 结构如何定位 RAG 链路哪一环拖慢/答错

- **朴素做法为何不行**：只打一条总日志，无法知道是检索慢、重排慢还是 LLM 慢，也不知道错误发生在哪一步。
- **我的方案**：`Span` 记录 `span_id/parent_id/start_ms/end_ms/tokens/status`，`Tracer.span()` 上下文管理器自动打时间戳并在异常时标记 error；`TraceAnalyzer` 按延迟排序找最慢 span、筛选 error span、汇总 token，输出结构化诊断（示例：llm_generate 1750ms、parse_output 报错）。

## 🧪 测试

```bash
python -m pytest -q
# 实测结果：39 passed in 0.66s（含 LLM-as-judge 的 mock 测试）
```

覆盖场景：

| 模块 | 覆盖内容 |
| --- | --- |
| `test_retrieval_metrics` | 命中率命中/未命中/top-k 截断、MRR 排名 1/2/未命中 |
| `test_generation_metrics` | 忠实度支持/幻觉/空答案、相关性切题/跑题 |
| `test_dataset_and_runner` | 数据集 id 校验、JSON 往返、指标汇总、未知指标、注册表 |
| `test_tracing` | span 延迟、时间倒挂校验、父子关系、异常状态、瓶颈与错误诊断 |
| `test_report` | JSON 可解析、HTML 自包含含指标、异常路径 |

指标均为规则式、无外部调用，`pytest` 离线可跑通。

## 📁 目录结构

```text
llm-eval-observability/
├── .github/workflows/ci.yml
├── src/llm_eval/
│   ├── config.py / errors.py / models.py
│   ├── demo.py                    # 示例数据集与 Trace（示例数据）
│   ├── core/{dataset,runner,judge}.py
│   ├── metrics/{base,retrieval,generation}.py
│   ├── tracing/{tracer,analyzer}.py
│   └── report/builder.py
├── tests/                         # 27 个离线单测
├── docs/{ARCHITECTURE,QUICKSTART,TROUBLESHOOTING}.md
├── examples/{run_eval,trace_diagnosis}.py
├── assets/screenshots/*.svg       # 示意图（Schematic）
├── scripts/generate_demo_dataset.py
└── pyproject.toml / requirements.txt / LICENSE / CHANGELOG.md
```

## 📚 技术栈

- **Python 3.10+**（开发验证 3.13）
- **pydantic 2.5+ / pydantic-settings 2.1+**：数据校验与配置
- **标准库**：json / re / time / uuid（评测与报告，无重量级依赖）
- **pytest 7.4+ / ruff**：测试与静态检查
- **可选**：Langfuse / LLM-as-judge 作为扩展方向（本项目用协议 + mock 保证离线）

## 🙏 参考与致谢

本项目为原创实现，核心代码独立编写。指标定义与思路参考以下真实开源项目，均按各自许可使用，特此致谢：

- **RAGAs**（MIT，https://github.com/explodinggradients/ragas）—— 参考其 **Faithfulness（忠实度）** 与 **AnswerRelevancy（答案相关性）** 的定义：忠实度=答案事实断言被上下文支持的比例。本项目用 **token 覆盖率做简化实现**，非等同原版（原版依赖 LLM 拆分并判定断言）。
- **Langfuse**（MIT，https://github.com/langfuse/langfuse）—— 参考其 **Trace/Span 层级埋点** 与 token/延迟可观测的理念；本项目用轻量 `Span`/`Tracer`/`TraceAnalyzer` 实现核心链路诊断，未依赖其 SDK。
- **TruLens**（MIT，https://github.com/truera/trulens）—— 参考其 RAG 三段式评估（上下文相关性、忠实度、答案相关性）的架构思路；本项目实现了其中忠实度与答案相关性的简化版。
- **DeepEval**（Apache-2.0，https://github.com/confident-ai/deepeval）—— 参考其 **AnswerRelevancy** 等指标定义与"评测即测试"的理念；本项目用 Jaccard 词面相似度做离线简化版。

> 说明：本项目未复制上述项目代码；所有评测数值、Trace 延迟与 token 均为**示例/demo 数据**，非真实观测值。

## 📄 许可证

MIT License © 2026 Zhu Guanghui。详见 [LICENSE](LICENSE)。

## 👤 作者

**朱光辉** —— 约 6 年开发经验（数据开发起家），近 2 年专注 AI 应用落地（RAG / Agent / Text-to-SQL / 数据治理）。
