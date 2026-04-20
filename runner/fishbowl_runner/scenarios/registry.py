from __future__ import annotations

from .scenario_defs import SCENARIOS


def get_scenarios(selected: list[str] | None = None):
    if not selected:
        return SCENARIOS
    wanted = {item.upper() for item in selected}
    return [s for s in SCENARIOS if s.scenario_id.upper() in wanted]
