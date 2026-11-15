"""脚本：把示例评测数据集导出为 JSON，供评测平台导入。

运行： python scripts/generate_demo_dataset.py > demo_dataset.json
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from llm_eval.demo import DEMO_CASES  # noqa: E402


def main() -> None:
    payload = {
        "name": "demo-faq-eval",
        "note": "示例数据（demo），非真实业务标注",
        "cases": [c.model_dump() for c in DEMO_CASES],
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
