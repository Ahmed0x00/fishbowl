from __future__ import annotations

from typing import Any

from ..client import HttpClient
from ..models import ScenarioContext, ScenarioDefinition, ScenarioResult, StepResult
from ..resources import get_resource


def make_result(defn: ScenarioDefinition, steps: list[StepResult], notes: list[str] | None = None) -> ScenarioResult:
    bug_signal = any(step.bug_signal for step in steps)
    needs_review = any(not step.ok for step in steps)
    return ScenarioResult(
        scenario_id=defn.scenario_id,
        title=defn.title,
        category=defn.category,
        actor_names=defn.actors_required,
        steps=steps,
        bug_signal=bug_signal,
        needs_review=needs_review,
        notes=notes or [],
    )


def client_for(ctx: ScenarioContext) -> HttpClient:
    return HttpClient(ctx.base_url, ctx.default_headers, timeout=ctx.timeout, dry_run=ctx.dry_run)


def actor(ctx: ScenarioContext, name: str):
    return ctx.actors.get(name)


def dry_or_live_step(name: str, response: dict[str, Any], *, expected_status: int | None = None, bug_on_success: bool = False) -> StepResult:
    if response.get("dry_run"):
        return StepResult(name=name, ok=True, details={"mode": "dry-run", "request": response.get("request")})
    status = response.get("status_code")
    ok = expected_status is None or status == expected_status
    return StepResult(
        name=name,
        ok=ok,
        status_code=status,
        bug_signal=bool(bug_on_success and response.get("ok")),
        details={"response": response.get("data"), "request": response.get("request")},
    )


def placeholder_resource_note(ctx: ScenarioContext, key: str) -> str | None:
    if get_resource(ctx.resources, key) is None:
        return f"Missing resource: {key}"
    return None
