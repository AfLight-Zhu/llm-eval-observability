"""示例2：Trace 链路埋点与瓶颈诊断（离线，示例数据）。

运行： python examples/trace_diagnosis.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from llm_eval.demo import build_demo_trace  # noqa: E402
from llm_eval.tracing.analyzer import TraceAnalyzer  # noqa: E402


def main() -> None:
    trace = build_demo_trace()
    analyzer = TraceAnalyzer(slow_span_ms=1000.0)
    diagnosis = analyzer.diagnose(trace)

    print(f"Trace: {diagnosis['trace_id']}  span 数: {diagnosis['span_count']}")
    print(f"总延迟: {diagnosis['total_latency_ms']} ms")
    print("最慢 span（示例数据）：")
    for item in diagnosis["slowest"]:
        print(f"  {item['name']:15s} {item['latency_ms']} ms")
    print("异常 span：")
    for item in diagnosis["errors"]:
        print(f"  {item['name']}: {item['error']}")
    print("token 用量：", diagnosis["tokens"])
    print("诊断建议：")
    for suggestion in diagnosis["suggestions"]:
        print(f"  - {suggestion}")


if __name__ == "__main__":
    main()
