from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
CREDENTIALS_PATH = DATA_DIR / "credentials.json"
RESOURCES_CANDIDATES = [
    DATA_DIR / "resources.json",
    DATA_DIR / "resources_data.json",
]


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def detect_resources_path() -> Path:
    for candidate in RESOURCES_CANDIDATES:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Could not find resources.json or resources_data.json")
