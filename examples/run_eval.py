"""示例1：对示例数据集跑评测，导出 JSON + HTML 报告（离线）。

运行： python examples/run_eval.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from llm_eval.demo import build_demo_dataset, build_demo_runner  # noqa: E402
from llm_eval.report.builder import ReportBuilder  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "reports"


def main() -> None:
    dataset = build_demo_dataset()
    report = build_demo_runner().run(dataset)

    print("数据集：", report.dataset_name, "样本数：", report.case_count)
    print("各指标均值（示例数据）：")
    for name, score in report.metrics.items():
        print(f"  {name:20s} {score:.3f}")

    builder = ReportBuilder()
    j = builder.to_json(report, OUT / "report.json")
    h = builder.to_html(report, OUT / "report.html")
    print(f"\nJSON 报告：{j}")
    print(f"HTML 报告：{h}")


if __name__ == "__main__":
    main()
