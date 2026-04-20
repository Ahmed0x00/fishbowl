from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class Actor:
    name: str
    user_id: str | None = None
    session_key: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass
class ScenarioContext:
    base_url: str
    default_headers: dict[str, str]
    actors: dict[str, Actor]
    resources: dict[str, Any]
    dry_run: bool = True
    timeout: float = 20.0


@dataclass
class StepResult:
    name: str
    ok: bool
    status_code: int | None = None
    bug_signal: bool = False
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class ScenarioResult:
    scenario_id: str
    title: str
    category: str
    actor_names: list[str]
    steps: list[StepResult]
    bug_signal: bool = False
    needs_review: bool = False
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "scenario_id": self.scenario_id,
            "title": self.title,
            "category": self.category,
            "actor_names": self.actor_names,
            "steps": [
                {
                    "name": s.name,
                    "ok": s.ok,
                    "status_code": s.status_code,
                    "bug_signal": s.bug_signal,
                    "details": s.details,
                }
                for s in self.steps
            ],
            "bug_signal": self.bug_signal,
            "needs_review": self.needs_review,
            "notes": self.notes,
        }


ScenarioFunc = Callable[[ScenarioContext], ScenarioResult]


@dataclass
class ScenarioDefinition:
    scenario_id: str
    title: str
    category: str
    actors_required: list[str]
    resources_required: list[str]
    description: str
    run: ScenarioFunc
