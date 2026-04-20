from __future__ import annotations

from typing import Any

from .models import Actor


ALIASES = {
    "anon": "anon",
    "user_a": "user_a",
    "user_b": "user_b",
    "admin_like": "admin_like",
    "restricted_user": "restricted_user",
    "deactivated_user": "deactivated_user",
}


def build_actors(credentials: dict[str, Any]) -> dict[str, Actor]:
    users = credentials.get("users", [])
    actors: dict[str, Actor] = {"anon": Actor(name="anon")}

    normalized: list[Actor] = []
    for idx, user in enumerate(users):
        normalized.append(
            Actor(
                name=user.get("name") or f"user_{idx+1}",
                user_id=user.get("id") or user.get("userId"),
                session_key=user.get("session-key") or user.get("session_key") or user.get("sessionKey"),
                raw=user,
            )
        )

    if normalized:
        actors["user_a"] = normalized[0]
    if len(normalized) > 1:
        actors["user_b"] = normalized[1]

    lower_map = {a.name.lower(): a for a in normalized}
    for alias in ("admin_like", "restricted_user", "deactivated_user"):
        if alias in lower_map:
            actors[alias] = lower_map[alias]

    return actors


def auth_headers(default_headers: dict[str, str], actor: Actor) -> dict[str, str]:
    headers = dict(default_headers)
    if actor.session_key:
        headers["session-key"] = actor.session_key
    else:
        headers.pop("session-key", None)
    return headers
