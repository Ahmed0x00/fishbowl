from __future__ import annotations

from typing import Any


def _flatten_into(out: dict[str, Any], prefix: str, value: Any) -> None:
    out[prefix] = value
    if isinstance(value, dict):
        for key, child in value.items():
            _flatten_into(out, f"{prefix}.{key}", child)


def flatten_resources(raw: dict[str, Any]) -> dict[str, Any]:
    if "seed_data" in raw:
        out: dict[str, Any] = {
            "seed_data": raw.get("seed_data", {}),
            "setup_results": raw.get("setup_results", {}),
            "http": raw.get("http", {}),
            "notes": raw.get("notes", []),
        }
        seed = raw.get("seed_data", {})
        for actor_name, actor_data in seed.items():
            _flatten_into(out, actor_name, actor_data)
        setup = raw.get("setup_results", {})
        for key, value in setup.items():
            _flatten_into(out, f"setup_results.{key}", value)
        return out
    return raw


def get_resource(resources: dict[str, Any], key: str, default: Any = None) -> Any:
    if key in resources:
        return resources[key]
    current: Any = resources
    for part in key.split("."):
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return default
    return current
