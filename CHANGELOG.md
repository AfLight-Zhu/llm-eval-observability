# 变更记录

本项目遵循语义化版本（SemVer）。

## 0.1.0 (2026-11)

- feat: RAG 评测指标（命中率 Hit Rate、MRR、忠实度 Faithfulness、答案相关性）
- feat: 可插拔指标注册表与规则式 Judge（离线可跑，预留 LLM-as-judge 扩展点）
- feat: Trace 链路埋点（span/token/延迟）与瓶颈/错误诊断
- feat: 评测数据集 JSON 管理与评测运行器
- feat: HTML（内联 SVG 条形图）/ JSON 报告导出
- test: 27 个离线单测，覆盖检索/生成指标、数据集、运行器、Trace 分析与报告
- docs: 补充架构说明、快速开始、排障指南与示意图
