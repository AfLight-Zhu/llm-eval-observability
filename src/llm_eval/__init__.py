"""LLM 应用评测与可观测平台。

为 RAG / Agent 应用提供两类能力：
  1) 评测（eval）：命中率、MRR、忠实度、答案相关性等指标，规则式离线可跑；
  2) 可观测（tracing）：span/token/延迟埋点，定位 RAG 链路的瓶颈与错误环节。

分层：
    config/errors/models       -> 基础设施
    metrics/                   -> 评测指标（可插拔）
    core/                      -> 数据集管理 + 评测编排
    tracing/                   -> 链路埋点与瓶颈分析
    report/                    -> HTML/JSON 报告生成
"""

__version__ = "0.1.0"
