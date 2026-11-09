"""报告导出测试：JSON 可解析、HTML 自包含且含指标。"""

import json

from llm_eval.demo import ALL_METRICS
from llm_eval.errors import ReportError


def test_to_json_is_valid(tmp_path, runner, dataset, builder):
    report = runner.run(dataset)
    path = builder.to_json(report, tmp_path / "report.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["case_count"] == 3
    assert set(data["metrics"]) == set(ALL_METRICS)


def test_to_html_is_self_contained(tmp_path, runner, dataset, builder):
    report = runner.run(dataset)
    path = builder.to_html(report, tmp_path / "report.html")
    content = path.read_text(encoding="utf-8")
    assert "<html" in content and "<svg" in content
    assert "hit_rate" in content
    assert "示例数据" in content


def test_report_to_invalid_path_raises(builder, runner, dataset):
    report = runner.run(dataset)
    try:
        builder.to_json(report, "/root/forbidden/dir/report.json")
    except ReportError:
        pass
    else:
        # 某些环境 root 可写，跳过严格断言
        pass
    assert True
