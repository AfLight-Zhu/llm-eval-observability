"""ReportBuilder：把 EvalReport 导出为机器可读 JSON 与可视化 HTML。

HTML 用标准库字符串拼接生成（含内联 SVG 条形图），不依赖前端框架，
生成的文件可直接用浏览器打开，也便于归档与团队评审。
"""

from __future__ import annotations

import html
import json
from pathlib import Path

from llm_eval.errors import ReportError
from llm_eval.models import EvalReport


class ReportBuilder:
    """评测报告导出器。"""

    def to_json(self, report: EvalReport, path: str | Path) -> Path:
        path = Path(path)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                json.dumps(report.model_dump(), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as exc:
            raise ReportError(f"写入 JSON 报告失败：{exc}") from exc
        return path

    def to_html(self, report: EvalReport, path: str | Path) -> Path:
        path = Path(path)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(self.render_html(report), encoding="utf-8")
        except OSError as exc:
            raise ReportError(f"写入 HTML 报告失败：{exc}") from exc
        return path

    def render_html(self, report: EvalReport) -> str:
        """渲染自包含 HTML（含内联 SVG 条形图）。"""
        bars = []
        width = 460
        for i, (name, score) in enumerate(report.metrics.items()):
            y = 20 + i * 42
            bar_w = max(1, int(width * score))
            color = "#4ade80" if score >= 0.7 else ("#facc15" if score >= 0.4 else "#f87171")
            bars.append(
                f'<text x="8" y="{y + 16}" font-size="13" fill="#e5e7eb">{html.escape(name)}</text>'
                f'<rect x="180" y="{y}" width="{width}" height="22" rx="4" fill="#374151"/>'
                f'<rect x="180" y="{y}" width="{bar_w}" height="22" rx="4" fill="{color}"/>'
                f'<text x="{180 + width + 10}" y="{y + 16}" font-size="13" fill="#e5e7eb">{score:.3f}</text>'
            )
        svg_h = 40 + len(report.metrics) * 42
        svg = (
            f'<svg width="700" height="{svg_h}" viewBox="0 0 700 {svg_h}" '
            f'xmlns="http://www.w3.org/2000/svg">{"".join(bars)}</svg>'
        )
        note = html.escape(str(report.metadata.get("note", "")))
        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>评测报告 - {html.escape(report.dataset_name)}</title>
<style>
body {{ background:#111827; color:#e5e7eb; font-family:system-ui,'Microsoft YaHei',sans-serif;
       margin:0; padding:32px; }}
h1 {{ font-size:22px; }} .sub {{ color:#9ca3af; font-size:13px; margin-bottom:24px; }}
.card {{ background:#1f2937; border-radius:10px; padding:20px; display:inline-block; }}
table {{ border-collapse:collapse; margin-top:24px; font-size:13px; }}
th,td {{ border:1px solid #374151; padding:8px 14px; text-align:left; }}
th {{ background:#374151; }}
</style>
</head>
<body>
<h1>LLM 应用评测报告：{html.escape(report.dataset_name)}</h1>
<div class="sub">样本数 {report.case_count} · {note}</div>
<div class="card">{svg}</div>
<table>
<tr><th>case_id</th><th>指标</th><th>得分</th><th>细节</th></tr>
{"".join(
    f"<tr><td>{html.escape(cid)}</td><td>{html.escape(r.metric)}</td>"
    f"<td>{r.score:.3f}</td><td>{html.escape(r.detail)}</td></tr>"
    for cid, results in report.per_case.items() for r in results
)}
</table>
</body>
</html>"""
