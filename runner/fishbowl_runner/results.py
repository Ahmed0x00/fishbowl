from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from .models import ScenarioResult


class ResultWriter:
    def __init__(self, out_dir: Path):
        self.out_dir = out_dir
        self.out_dir.mkdir(parents=True, exist_ok=True)

    def write_jsonl(self, filename: str, results: Iterable[ScenarioResult]) -> Path:
        path = self.out_dir / filename
        with path.open("w", encoding="utf-8") as f:
            for result in results:
                f.write(json.dumps(result.to_dict(), ensure_ascii=False) + "\n")
        return path
