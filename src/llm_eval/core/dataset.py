"""评测数据集管理：从 JSON 加载/保存样本，做边界校验。"""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import ValidationError

from llm_eval.errors import DatasetError
from llm_eval.models import EvalCase


class Dataset:
    """评测数据集：一组 EvalCase，可按 id 索引。"""

    def __init__(self, name: str, cases: list[EvalCase]) -> None:
        if not name.strip():
            raise DatasetError("数据集名称不能为空")
        if not cases:
            raise DatasetError("数据集不能为空")
        ids = [c.case_id for c in cases]
        if len(ids) != len(set(ids)):
            raise DatasetError("数据集存在重复 case_id")
        self.name = name
        self.cases = list(cases)

    def __len__(self) -> int:
        return len(self.cases)

    @classmethod
    def from_json(cls, path: str | Path) -> "Dataset":
        path = Path(path)
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            name = raw["name"]
            cases = [EvalCase(**item) for item in raw["cases"]]
        except (OSError, KeyError, json.JSONDecodeError, ValidationError) as exc:
            raise DatasetError(f"加载数据集失败：{exc}") from exc
        return cls(name, cases)

    def to_json(self, path: str | Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"name": self.name, "cases": [c.model_dump() for c in self.cases]}
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
