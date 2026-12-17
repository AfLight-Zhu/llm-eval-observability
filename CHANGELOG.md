# 变更记录

本项目遵循语义化版本（SemVer）。

## 0.2.0 (2026-12)

- feat: 新增 `LLMJudge`（LLM-as-judge 忠实度裁判，OpenAI 兼容网关如 DeepSeek）与 `parse_score`、`build_judge(settings)`
- feat: 新增 `examples/llm_judge.py`：规则裁判与真实模型裁判对比演示
- feat: 配置新增 `LLMEVAL_JUDGE_BASE_URL`，`.env.example` 补充 DeepSeek 示例
- test: 新增 12 个离线测试（mock HTTP）覆盖分数解析、请求构造、错误映射与裁判选择，共 39 passed

## 0.1.0 (2026-11)

- feat: RAG 评测指标（命中率 Hit Rate、MRR、忠实度 Faithfulness、答案相关性）
- feat: 可插拔指标注册表与规则式 Judge（离线可跑，预留 LLM-as-judge 扩展点）
- feat: Trace 链路埋点（span/token/延迟）与瓶颈/错误诊断
- feat: 评测数据集 JSON 管理与评测运行器
- feat: HTML（内联 SVG 条形图）/ JSON 报告导出
- test: 27 个离线单测，覆盖检索/生成指标、数据集、运行器、Trace 分析与报告
- docs: 补充架构说明、快速开始、排障指南与示意图
