from __future__ import annotations

import urllib.error
import urllib.request
from typing import Any

from ..models import ScenarioContext, ScenarioDefinition, StepResult
from ..resources import get_resource
from .common import actor, client_for, dry_or_live_step, make_result


def _missing_actor_step(name: str, actor_name: str) -> StepResult:
    return StepResult(name=name, ok=False, details={"error": f"Missing actor: {actor_name}"})


def _missing_resource_step(name: str, resource_name: str) -> StepResult:
    return StepResult(name=name, ok=False, details={"error": f"Missing resource: {resource_name}"})


def _scenario_join_001(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "JOIN-001")
    act = actor(ctx, "user_b") or actor(ctx, "user_a")
    bowl_id = get_resource(ctx.resources, "ahmed.feedId")
    if not act:
        return make_result(definition, [_missing_actor_step("join attempt", "user_b|user_a")])
    if not bowl_id:
        return make_result(definition, [_missing_resource_step("join attempt", "ahmed.feedId")])
    resp = client_for(ctx).request(act, "POST", f"bowl/{bowl_id}/join", json_body={})
    return make_result(definition, [dry_or_live_step("restricted bowl direct join attempt", resp, bug_on_success=True)])


def _scenario_join_002(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "JOIN-002")
    note = "No join code in current resources; scenario is scaffolded only until a real join code is added."
    return make_result(definition, [StepResult(name="join-by-code scaffold", ok=True, details={"mode": "scaffolded"})], [note])


def _scenario_join_003(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "JOIN-003")
    act = actor(ctx, "user_b") or actor(ctx, "user_a")
    bowl_id = get_resource(ctx.resources, "ahmed.feedId")
    if not act:
        return make_result(definition, [_missing_actor_step("requestJoin JSON", "user_b|user_a")])
    if not bowl_id:
        return make_result(definition, [_missing_resource_step("requestJoin JSON", "ahmed.feedId")])
    client = client_for(ctx)
    json_resp = client.request(act, "POST", f"bowl/{bowl_id}/requestJoin", json_body={"joinReason": "", "multipleChoiceAnswer": ""})
    form_resp = client.request(act, "POST", f"bowl/{bowl_id}/requestJoin", form_body={"joinReason": "", "multipleChoiceAnswer": ""})
    return make_result(definition, [
        dry_or_live_step("requestJoin JSON invalid payload", json_resp),
        dry_or_live_step("requestJoin form invalid payload", form_resp),
    ])


def _scenario_join_004(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "JOIN-004")
    act = actor(ctx, "user_b") or actor(ctx, "user_a")
    bowl_id = get_resource(ctx.resources, "ahmed.feedId")
    if not act:
        return make_result(definition, [_missing_actor_step("updateJoinRequestReason", "user_b|user_a")])
    if not bowl_id:
        return make_result(definition, [_missing_resource_step("updateJoinRequestReason", "ahmed.feedId")])
    resp = client_for(ctx).request(act, "POST", f"bowl/{bowl_id}/updateJoinRequestReason", json_body={"joinReason": "X" * 5000})
    return make_result(definition, [dry_or_live_step("updateJoinRequestReason oversized payload", resp)])


def _scenario_mod_001(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "MOD-001")
    act = actor(ctx, "user_a")
    bowl_id = get_resource(ctx.resources, "ahmed.feedId")
    comment_id = get_resource(ctx.resources, "setup_results.ahmed_comment_id_on_john_post")
    post_id = get_resource(ctx.resources, "john.postIds.own_bowl_post")
    if not act:
        return make_result(definition, [_missing_actor_step("blockUserByComment", "user_a")])
    missing = [name for name, value in [("ahmed.feedId", bowl_id), ("setup_results.ahmed_comment_id_on_john_post", comment_id), ("john.postIds.own_bowl_post", post_id)] if not value]
    if missing:
        return make_result(definition, [StepResult(name="blockUserByComment", ok=False, details={"error": "Missing resources", "missing": missing})])
    resp = client_for(ctx).request(act, "POST", f"bowl/{bowl_id}/blockUserByComment", json_body={"commentId": comment_id, "postId": post_id, "timeRange": 0})
    return make_result(definition, [dry_or_live_step("cross-bowl blockUserByComment", resp, bug_on_success=True)])


def _scenario_mod_002(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "MOD-002")
    note = "No reportId in current resources; scenario is scaffolded until a report resource is added."
    return make_result(definition, [StepResult(name="report retrieval scaffold", ok=True, details={"mode": "scaffolded"})], [note])


def _scenario_search_001(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "SEARCH-001")
    act = actor(ctx, "user_a")
    if not act:
        return make_result(definition, [_missing_actor_step("user search matrix", "user_a")])
    client = client_for(ctx)
    r1 = client.request(act, "GET", "user/search", params={"includeSelf": "true", "q": "John"})
    r2 = client.request(act, "GET", "searchsuggest/typeahead", params={"q": "Joh"})
    return make_result(definition, [
        dry_or_live_step("direct user search", r1),
        dry_or_live_step("typeahead search", r2),
    ])


def _scenario_search_002(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "SEARCH-002")
    act = actor(ctx, "user_a")
    if not act:
        return make_result(definition, [_missing_actor_step("address book enumeration", "user_a")])
    payload = {"contacts": [{"email": "mrjohnham2000@gmail.com"}, {"email": "nobody@example.invalid"}]}
    r1 = client_for(ctx).request(act, "POST", "user/addressBook", json_body=payload)
    r2 = client_for(ctx).request(act, "GET", "contacts/findUsersInAddressBook")
    return make_result(definition, [
        dry_or_live_step("upload address book probe", r1),
        dry_or_live_step("fetch matched address book users", r2),
    ])


def _scenario_share_001(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "SHARE-001")
    act = actor(ctx, "user_b") or actor(ctx, "user_a")
    post_id = get_resource(ctx.resources, "ahmed.postIds.own_bowl_post")
    if not act:
        return make_result(definition, [_missing_actor_step("shareUrl unauthorized object", "user_b|user_a")])
    if not post_id:
        return make_result(definition, [_missing_resource_step("shareUrl unauthorized object", "ahmed.postIds.own_bowl_post")])
    resp = client_for(ctx).request(act, "GET", f"post/{post_id}/shareUrl")
    step = dry_or_live_step("private post shareUrl fetch", resp, bug_on_success=True)
    if not resp.get("dry_run") and resp.get("status_code") in {401, 403, 404}:
        step.ok = True
    return make_result(definition, [step])


def _scenario_share_002(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "SHARE-002")
    act = actor(ctx, "user_b") or actor(ctx, "user_a")
    post_id = get_resource(ctx.resources, "ahmed.postIds.own_bowl_post")
    if not act:
        return make_result(definition, [_missing_actor_step("preview unauthorized object", "user_b|user_a")])
    if not post_id:
        return make_result(definition, [_missing_resource_step("preview unauthorized object", "ahmed.postIds.own_bowl_post")])
    resp = client_for(ctx).request(act, "GET", f"post/{post_id}/preview")
    step = dry_or_live_step("private post preview fetch", resp, bug_on_success=True)
    if not resp.get("dry_run") and resp.get("status_code") in {401, 403, 404}:
        step.ok = True
    return make_result(definition, [step])


def _scenario_link_001(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "LINK-001")
    act = actor(ctx, "user_a")
    if not act:
        return make_result(definition, [_missing_actor_step("link preview", "user_a")])
    resp = client_for(ctx).request(act, "POST", "link/getPreview", json_body={"url": "http://127.0.0.1/"})
    return make_result(definition, [dry_or_live_step("link preview SSRF probe", resp, bug_on_success=True)])


def _scenario_room_001(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "ROOM-001")
    thread_id = get_resource(ctx.resources, "setup_results.thread_ahmed_to_john")
    act = actor(ctx, "user_b") or actor(ctx, "user_a")
    if not act:
        return make_result(definition, [_missing_actor_step("muteRequest", "user_b|user_a")])
    if not thread_id:
        return make_result(definition, [StepResult(name="muteRequest scaffold", ok=True, details={"mode": "scaffolded", "reason": "No roomId in resources; threadId exists but roomId does not."})])
    return make_result(definition, [StepResult(name="muteRequest scaffold", ok=True, details={"mode": "scaffolded", "reason": "No roomId in resources."})])


def _scenario_room_002(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "ROOM-002")
    return make_result(definition, [StepResult(name="speak/listen scaffold", ok=True, details={"mode": "scaffolded", "reason": "No roomId in current resources."})])


def _scenario_user_001(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "USER-001")
    act = actor(ctx, "user_a")
    if not act:
        return make_result(definition, [_missing_actor_step("user/update", "user_a")])
    client = client_for(ctx)
    payload_a = {"firstName": "Ahmed", "bio": "runner-variant-a"}
    payload_b = {"bio": "runner-variant-b", "linkedinUrl": "https://example.com/test"}
    r1 = client.request(act, "POST", "user/update", json_body=payload_a)
    r2 = client.request(act, "POST", "user/update", form_body=payload_b)
    return make_result(definition, [
        dry_or_live_step("user/update JSON variant", r1),
        dry_or_live_step("user/update form variant", r2),
    ])


def _scenario_user_002(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "USER-002")
    act = actor(ctx, "user_a")
    if not act:
        return make_result(definition, [_missing_actor_step("changeCompany", "user_a")])
    payload = {
        "company": "Tesla",
        "division": "Engineering",
        "provider": "linkedin",
        "linkedinId": "1234567890",
        "apikey": "mixed-flow-probe",
        "email": "mrjohnham2000@gmail.com",
        "validationCode": "000000",
    }
    r1 = client_for(ctx).request(act, "POST", "user/changeCompany", json_body=payload)
    return make_result(definition, [dry_or_live_step("changeCompany mixed-flow payload", r1)])


def _scenario_user_003(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "USER-003")
    act = actor(ctx, "user_a")
    if not act:
        return make_result(definition, [_missing_actor_step("user/update fuzz matrix", "user_a")])
    client = client_for(ctx)
    payloads = [
        ("json empty bio", {"bio": ""}),
        ("json whitespace bio", {"bio": "   "}),
        ("json null-like fields omitted baseline", {"firstName": "Ahmed", "bio": "matrix-a"}),
        ("json oversized bio", {"bio": "X" * 10000}),
        ("json extra fields", {"bio": "matrix-extra", "linkedinUrl": "https://example.com/a", "unexpectedField": "surprise"}),
        ("json profile url", {"profileUrl": "https://example.com/profile-test"}),
    ]
    steps = []
    for label, body in payloads:
        resp = client.request(act, "POST", "user/update", json_body=body)
        steps.append(dry_or_live_step(label, resp))
    return make_result(definition, steps)


def _scenario_share_003(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "SHARE-003")
    act = actor(ctx, "user_b") or actor(ctx, "user_a")
    if not act:
        return make_result(definition, [_missing_actor_step("share state matrix", "user_b|user_a")])
    targets = [
        ("Ahmed own bowl post shareUrl", get_resource(ctx.resources, "ahmed.postIds.own_bowl_post"), "shareUrl"),
        ("Ahmed own bowl post preview", get_resource(ctx.resources, "ahmed.postIds.own_bowl_post"), "preview"),
        ("Ahmed foreign bowl post shareUrl", get_resource(ctx.resources, "ahmed.postIds.foreign_bowl_post"), "shareUrl"),
        ("Ahmed foreign bowl post preview", get_resource(ctx.resources, "ahmed.postIds.foreign_bowl_post"), "preview"),
    ]
    client = client_for(ctx)
    steps = []
    notes = []
    for label, post_id, suffix in targets:
        if not post_id:
            steps.append(_missing_resource_step(label, f"post id for {label}"))
            continue
        resp = client.request(act, "GET", f"post/{post_id}/{suffix}")
        step = dry_or_live_step(label, resp, bug_on_success=True)
        if not resp.get("dry_run") and resp.get("status_code") in {401, 403, 404}:
            step.ok = True
        steps.append(step)
        if not resp.get("dry_run"):
            data = resp.get("data")
            if isinstance(data, dict):
                msg = data.get("message") or (data.get("error") or {}).get("message")
                if msg:
                    notes.append(f"{label}: {msg}")
    return make_result(definition, steps, notes)


def _scenario_share_004(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "SHARE-004")
    foreign_post = get_resource(ctx.resources, "ahmed.postIds.foreign_bowl_post")
    if not foreign_post:
        return make_result(definition, [_missing_resource_step("preview actor matrix", "ahmed.postIds.foreign_bowl_post")])
    client = client_for(ctx)
    steps = []
    notes = []
    for actor_name in ["anon", "user_a", "user_b"]:
        act = actor(ctx, actor_name)
        if not act:
            steps.append(_missing_actor_step(f"foreign preview as {actor_name}", actor_name))
            continue
        resp = client.request(act, "GET", f"post/{foreign_post}/preview")
        bug_on_success = actor_name in {"anon", "user_b"}
        step = dry_or_live_step(f"foreign preview as {actor_name}", resp, bug_on_success=bug_on_success)
        if not resp.get("dry_run") and actor_name in {"anon", "user_b"} and resp.get("status_code") in {401, 403, 404}:
            step.ok = True
        steps.append(step)
        if not resp.get("dry_run") and isinstance(resp.get("data"), dict):
            msg = resp["data"].get("message") or (resp["data"].get("error") or {}).get("message")
            if msg:
                notes.append(f"{actor_name}: {msg}")
    return make_result(definition, steps, notes)


def _scenario_share_005(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "SHARE-005")
    foreign_post = get_resource(ctx.resources, "ahmed.postIds.foreign_bowl_post")
    user_b = actor(ctx, "user_b") or actor(ctx, "user_a")
    if not foreign_post:
        return make_result(definition, [_missing_resource_step("preview asset fetch", "ahmed.postIds.foreign_bowl_post")])
    if not user_b:
        return make_result(definition, [_missing_actor_step("preview asset fetch", "user_b|user_a")])
    client = client_for(ctx)
    preview_resp = client.request(user_b, "GET", f"post/{foreign_post}/preview")
    steps = [dry_or_live_step("fetch preview metadata", preview_resp, bug_on_success=True)]
    notes = []
    if preview_resp.get("dry_run"):
        return make_result(definition, steps, notes)
    data = preview_resp.get("data")
    if isinstance(data, dict) and data.get("url"):
        asset_url = data["url"]
        import urllib.request, urllib.error
        try:
            req = urllib.request.Request(asset_url, method="GET")
            with urllib.request.urlopen(req, timeout=ctx.timeout) as resp:
                content_type = resp.headers.get("Content-Type")
                content_length = resp.headers.get("Content-Length")
                steps.append(StepResult(
                    name="fetch leaked preview asset directly",
                    ok=True,
                    status_code=getattr(resp, 'status', 200),
                    bug_signal=True,
                    details={"content_type": content_type, "content_length": content_length, "url": asset_url},
                ))
        except urllib.error.HTTPError as e:
            steps.append(StepResult(
                name="fetch leaked preview asset directly",
                ok=True,
                status_code=e.code,
                bug_signal=False,
                details={"url": asset_url, "error": f"HTTP {e.code}"},
            ))
        except Exception as e:
            steps.append(StepResult(
                name="fetch leaked preview asset directly",
                ok=False,
                bug_signal=False,
                details={"url": asset_url, "error": str(e)},
            ))
        notes.append(f"asset_url: {asset_url}")
    return make_result(definition, steps, notes)


def _scenario_search_003(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "SEARCH-003")
    act = actor(ctx, "user_a")
    if not act:
        return make_result(definition, [_missing_actor_step("search privacy matrix", "user_a")])
    client = client_for(ctx)
    steps = []
    matrix = [
        ("search for Ahmed exact", "GET", "user/search", {"q": "Ahmed Mohamed", "includeSelf": "false"}),
        ("search for John exact", "GET", "user/search", {"q": "John Hammond", "includeSelf": "false"}),
        ("post search Ahmed bowl text", "GET", "search/post", {"q": "setup post in Ahmed bowl"}),
        ("comment search Ahmed text", "GET", "search/comment", {"q": "setup comment from Ahmed"}),
    ]
    for name, method, path, params in matrix:
        resp = client.request(act, method, path, params=params)
        steps.append(dry_or_live_step(name, resp))
    return make_result(definition, steps)


def _scenario_react_001(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "REACT-001")
    act = actor(ctx, "user_b") or actor(ctx, "user_a")
    target_post = get_resource(ctx.resources, "ahmed.postIds.own_bowl_post")
    if not act:
        return make_result(definition, [_missing_actor_step("reaction auth boundary", "user_b|user_a")])
    if not target_post:
        return make_result(definition, [_missing_resource_step("reaction auth boundary", "ahmed.postIds.own_bowl_post")])
    client = client_for(ctx)
    steps = []
    payloads = [
        ("valid reaction baseline", {"reactionType": 0, "signType": 0}),
        ("negative reactionType", {"reactionType": -1, "signType": 0}),
        ("large reactionType", {"reactionType": 999, "signType": 0}),
        ("elevated signType", {"reactionType": 0, "signType": 5}),
    ]
    for label, body in payloads:
        resp = client.request(act, "POST", f"post/{target_post}/like", json_body=body)
        steps.append(dry_or_live_step(label, resp, bug_on_success=(label != "valid reaction baseline")))
    return make_result(definition, steps)


def _scenario_mod_003(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "MOD-003")
    act = actor(ctx, "user_b") or actor(ctx, "user_a")
    thread_id = get_resource(ctx.resources, "setup_results.thread_ahmed_to_john")
    target_user = get_resource(ctx.resources, "ahmed.userId")
    if not act:
        return make_result(definition, [_missing_actor_step("thread block authz", "user_b|user_a")])
    if not thread_id or not target_user:
        return make_result(definition, [StepResult(name="thread block authz", ok=False, details={"error": "Missing thread_id or target_user", "thread_id": thread_id, "target_user": target_user})])
    resp = client_for(ctx).request(act, "POST", f"thread/{thread_id}/blockUser", json_body={"internalUserId": target_user})
    return make_result(definition, [dry_or_live_step("thread block with userId-as-internalUserId", resp, bug_on_success=True)])


def _scenario_search_004(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "SEARCH-004")
    client = client_for(ctx)
    steps = []
    notes = []
    actors_to_try = ["user_a", "user_b", "anon"]
    queries = [
        ("seeded post text in post search", "search/post", {"q": "setup post in Ahmed bowl"}),
        ("seeded comment text in comment search", "search/comment", {"q": "setup comment from Ahmed on John post"}),
    ]
    for actor_name in actors_to_try:
        act = actor(ctx, actor_name)
        if not act:
            steps.append(_missing_actor_step(f"search as {actor_name}", actor_name))
            continue
        for label, path, params in queries:
            resp = client.request(act, "GET", path, params=params)
            step = dry_or_live_step(f"{label} as {actor_name}", resp)
            steps.append(step)
            if not resp.get("dry_run") and isinstance(resp.get("data"), list):
                notes.append(f"{label} as {actor_name}: list_len={len(resp['data'])}")
            elif not resp.get("dry_run") and isinstance(resp.get("data"), dict):
                msg = resp['data'].get('message') or (resp['data'].get('error') or {}).get('message')
                if msg:
                    notes.append(f"{label} as {actor_name}: {msg}")
    return make_result(definition, steps, notes)


def _scenario_search_005(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "SEARCH-005")
    client = client_for(ctx)
    steps = []
    act = actor(ctx, "user_a")
    if not act:
        return make_result(definition, [_missing_actor_step("typeahead/discovery matrix", "user_a")])
    queries = [
        ("typeahead Ahmed", "searchsuggest/typeahead", {"q": "Ahmed"}),
        ("typeahead John", "searchsuggest/typeahead", {"q": "John"}),
        ("company autocomplete Tesla", "companies/searchAutocomplete", {"q": "Tesla"}),
        ("mentions company Tesla", "mentions/searchCompany", {"q": "Tesla"}),
    ]
    for label, path, params in queries:
        resp = client.request(act, "GET", path, params=params)
        steps.append(dry_or_live_step(label, resp))
    return make_result(definition, steps)


def _scenario_search_006(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "SEARCH-006")
    act = actor(ctx, "user_a")
    if not act:
        return make_result(definition, [_missing_actor_step("address book oracle variants", "user_a")])
    client = client_for(ctx)
    payloads = [
        ("addressBook emails list", {"emails": ["mrjohnham2000@gmail.com", "nobody@example.invalid"]}),
        ("addressBook contacts objects", {"contacts": [{"email": "mrjohnham2000@gmail.com"}, {"email": "nobody@example.invalid"}]}),
        ("addressBook phones list", {"phones": ["+15550001111"]}),
    ]
    steps = []
    notes = []
    for label, body in payloads:
        resp = client.request(act, "POST", "user/addressBook", json_body=body)
        steps.append(dry_or_live_step(label, resp))
        if not resp.get("dry_run") and isinstance(resp.get("data"), dict):
            notes.append(f"{label}: {resp['data']}")
    follow = client.request(act, "GET", "contacts/findUsersInAddressBook")
    steps.append(dry_or_live_step("findUsersInAddressBook after variants", follow))
    if not follow.get("dry_run") and isinstance(follow.get("data"), list):
        notes.append(f"findUsersInAddressBook count={len(follow['data'])}")
    return make_result(definition, steps, notes)


def _scenario_bowl_001(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "BOWL-001")
    act = actor(ctx, "user_b")
    bowl_id = get_resource(ctx.resources, "ahmed.feedId")
    if not act:
        return make_result(definition, [_missing_actor_step("bowl join/request/cancel matrix", "user_b")])
    if not bowl_id:
        return make_result(definition, [_missing_resource_step("bowl join/request/cancel matrix", "ahmed.feedId")])
    client = client_for(ctx)
    steps = []
    for label, path, body in [
        ("direct join Ahmed bowl", f"bowl/{bowl_id}/join", {}),
        ("requestJoin Ahmed bowl", f"bowl/{bowl_id}/requestJoin", {"joinReason": "test-request"}),
        ("cancelJoinRequest Ahmed bowl", f"bowl/{bowl_id}/cancelJoinRequest", {}),
    ]:
        resp = client.request(act, "POST", path, json_body=body)
        steps.append(dry_or_live_step(label, resp, bug_on_success=(label == "direct join Ahmed bowl")))
    return make_result(definition, steps)


def _scenario_bowl_002(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "BOWL-002")
    act = actor(ctx, "user_b")
    bowl_id = get_resource(ctx.resources, "ahmed.feedId")
    if not act:
        return make_result(definition, [_missing_actor_step("bowl mutation authz", "user_b")])
    if not bowl_id:
        return make_result(definition, [_missing_resource_step("bowl mutation authz", "ahmed.feedId")])
    client = client_for(ctx)
    steps = []
    mutations = [
        ("changeJoinMode unauthorized", f"bowl/{bowl_id}/changeJoinMode", {"joinMode": 1}),
        ("changeRequestToJoinSettings unauthorized", f"bowl/{bowl_id}/changeRequestToJoinSettings", {"isJoinReasonRequired": True, "shouldRequestPhoto": True}),
    ]
    for label, path, body in mutations:
        resp = client.request(act, "POST", path, json_body=body)
        steps.append(dry_or_live_step(label, resp, bug_on_success=True))
    return make_result(definition, steps)


def _scenario_bowl_003(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "BOWL-003")
    act = actor(ctx, "user_b")
    target_bowl = get_resource(ctx.resources, "ahmed.feedId")
    foreign_comment = get_resource(ctx.resources, "setup_results.ahmed_comment_id_on_john_post")
    foreign_post = get_resource(ctx.resources, "john.postIds.own_bowl_post")
    if not act:
        return make_result(definition, [_missing_actor_step("cross-bowl block routes", "user_b")])
    missing = [k for k, v in [("ahmed.feedId", target_bowl), ("setup_results.ahmed_comment_id_on_john_post", foreign_comment), ("john.postIds.own_bowl_post", foreign_post)] if not v]
    if missing:
        return make_result(definition, [StepResult(name="cross-bowl block routes", ok=False, details={"error": "Missing resources", "missing": missing})])
    client = client_for(ctx)
    r1 = client.request(act, "POST", f"bowl/{target_bowl}/blockUserByComment", json_body={"commentId": foreign_comment, "postId": foreign_post, "timeRange": 0})
    r2 = client.request(act, "POST", f"bowl/{target_bowl}/blockUserByPost", json_body={"postId": foreign_post, "timeRange": 0})
    return make_result(definition, [
        dry_or_live_step("blockUserByComment cross-bowl as non-admin", r1, bug_on_success=True),
        dry_or_live_step("blockUserByPost cross-bowl as non-admin", r2, bug_on_success=True),
    ])


def _scenario_bowl_004(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "BOWL-004")
    act = actor(ctx, "user_b")
    bowl_id = get_resource(ctx.resources, "ahmed.feedId")
    target_user = get_resource(ctx.resources, "john.userId")
    if not act:
        return make_result(definition, [_missing_actor_step("join approval authz", "user_b")])
    if not bowl_id or not target_user:
        return make_result(definition, [StepResult(name="join approval authz", ok=False, details={"error": "Missing bowl_id or target_user", "bowl_id": bowl_id, "target_user": target_user})])
    client = client_for(ctx)
    r1 = client.request(act, "POST", f"bowl/{bowl_id}/approveJoinRequest", json_body={"userId": target_user})
    r2 = client.request(act, "POST", f"bowl/{bowl_id}/dismissJoinRequest", json_body={"userId": target_user})
    r3 = client.request(act, "POST", f"bowl/{bowl_id}/approveAllJoinRequests", json_body={})
    r4 = client.request(act, "POST", f"bowl/{bowl_id}/dismissAllJoinRequests", json_body={})
    return make_result(definition, [
        dry_or_live_step("approveJoinRequest unauthorized", r1, bug_on_success=True),
        dry_or_live_step("dismissJoinRequest unauthorized", r2, bug_on_success=True),
        dry_or_live_step("approveAllJoinRequests unauthorized", r3, bug_on_success=True),
        dry_or_live_step("dismissAllJoinRequests unauthorized", r4, bug_on_success=True),
    ])


def _scenario_share_006(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "SHARE-006")
    act = actor(ctx, "user_b") or actor(ctx, "user_a")
    if not act:
        return make_result(definition, [_missing_actor_step("preview denial-reason matrix", "user_b|user_a")])
    targets = [
        ("Ahmed own bowl post", get_resource(ctx.resources, "ahmed.postIds.own_bowl_post")),
        ("Ahmed foreign bowl post", get_resource(ctx.resources, "ahmed.postIds.foreign_bowl_post")),
        ("John own bowl post", get_resource(ctx.resources, "john.postIds.own_bowl_post")),
        ("John foreign bowl post", get_resource(ctx.resources, "john.postIds.foreign_bowl_post")),
    ]
    client = client_for(ctx)
    steps = []
    notes = []
    for label, post_id in targets:
        if not post_id:
            steps.append(_missing_resource_step(label, f"post id for {label}"))
            continue
        share_resp = client.request(act, "GET", f"post/{post_id}/shareUrl")
        preview_resp = client.request(act, "GET", f"post/{post_id}/preview")
        share_step = dry_or_live_step(f"{label} shareUrl", share_resp, bug_on_success=True)
        preview_step = dry_or_live_step(f"{label} preview", preview_resp, bug_on_success=True)
        if not share_resp.get("dry_run") and share_resp.get("status_code") in {401, 403, 404}:
            share_step.ok = True
        if not preview_resp.get("dry_run") and preview_resp.get("status_code") in {401, 403, 404}:
            preview_step.ok = True
        steps.extend([share_step, preview_step])
        for kind, resp in [("share", share_resp), ("preview", preview_resp)]:
            if not resp.get("dry_run") and isinstance(resp.get("data"), dict):
                data = resp["data"]
                msg = data.get("message") or (data.get("error") or {}).get("message")
                if msg:
                    notes.append(f"{label} {kind}: {msg}")
                elif data.get("url"):
                    notes.append(f"{label} {kind}: url={data['url']}")
    return make_result(definition, steps, notes)


def _scenario_share_007(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "SHARE-007")
    act = actor(ctx, "user_b") or actor(ctx, "user_a")
    post_id = get_resource(ctx.resources, "ahmed.postIds.foreign_bowl_post")
    if not act:
        return make_result(definition, [_missing_actor_step("preview replay/cache persistence", "user_b|user_a")])
    if not post_id:
        return make_result(definition, [_missing_resource_step("preview replay/cache persistence", "ahmed.postIds.foreign_bowl_post")])
    client = client_for(ctx)
    steps = []
    notes = []
    preview1 = client.request(act, "GET", f"post/{post_id}/preview")
    preview2 = client.request(act, "GET", f"post/{post_id}/preview")
    share_after = client.request(act, "GET", f"post/{post_id}/shareUrl")
    steps.append(dry_or_live_step("preview first fetch", preview1, bug_on_success=True))
    steps.append(dry_or_live_step("preview second fetch", preview2, bug_on_success=True))
    share_step = dry_or_live_step("shareUrl after preview fetches", share_after, bug_on_success=True)
    if not share_after.get("dry_run") and share_after.get("status_code") in {401, 403, 404}:
        share_step.ok = True
    steps.append(share_step)

    preview_url = None
    if not preview1.get("dry_run") and isinstance(preview1.get("data"), dict) and preview1["data"].get("url"):
        preview_url = preview1["data"]["url"]
        notes.append(f"preview1_url={preview_url}")
    if not preview2.get("dry_run") and isinstance(preview2.get("data"), dict) and preview2["data"].get("url"):
        notes.append(f"preview2_url={preview2['data']['url']}")

    if preview_url:
        try:
            req = urllib.request.Request(preview_url, method="GET", headers={"User-Agent": "fishbowl-runner/1.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                content_type = resp.headers.get("Content-Type")
                status_code = getattr(resp, "status", 200)
                body = resp.read(64)
            steps.append(StepResult(
                name="direct preview asset fetch",
                ok=status_code == 200,
                status_code=status_code,
                bug_signal=status_code == 200,
                details={"response": {"contentType": content_type, "bodyPrefixHex": body.hex(), "url": preview_url}},
            ))
        except urllib.error.HTTPError as e:
            steps.append(StepResult(
                name="direct preview asset fetch",
                ok=True,
                status_code=e.code,
                bug_signal=False,
                details={"response": {"message": str(e), "url": preview_url}},
            ))
        except Exception as e:
            steps.append(StepResult(
                name="direct preview asset fetch",
                ok=False,
                bug_signal=False,
                details={"error": str(e), "url": preview_url},
            ))

    return make_result(definition, steps, notes)


def _scenario_bowl_005(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "BOWL-005")
    admin = actor(ctx, "user_a")
    member = actor(ctx, "user_b")
    bowl_id = get_resource(ctx.resources, "ahmed.feedId")
    if not admin or not member:
        return make_result(definition, [
            _missing_actor_step("post-approval updateJoinRequestReason ghost-state", "user_a" if not admin else "user_b")
        ])
    if not bowl_id:
        return make_result(definition, [_missing_resource_step("post-approval updateJoinRequestReason ghost-state", "ahmed.feedId")])
    client = client_for(ctx)
    steps = []
    notes = []
    update_values = [
        "ghost-update-after-membership",
        "ghost-update-after-membership-second-write",
    ]
    for idx, reason in enumerate(update_values, start=1):
        update_resp = client.request(member, "POST", f"bowl/{bowl_id}/updateJoinRequestReason", json_body={"joinReason": reason})
        steps.append(dry_or_live_step(f"updateJoinRequestReason after membership #{idx}", update_resp, bug_on_success=True))
    queue_resp = client.request(admin, "GET", f"bowl/{bowl_id}/incomingJoinRequests")
    cancel_resp = client.request(member, "POST", f"bowl/{bowl_id}/cancelJoinRequest", json_body={})
    join_resp = client.request(member, "POST", f"bowl/{bowl_id}/join", json_body={})
    request_resp = client.request(member, "POST", f"bowl/{bowl_id}/requestJoin", json_body={"joinReason": "re-request-after-membership"})
    for name, resp, bug_on_success in [
        ("incomingJoinRequests after ghost update", queue_resp, False),
        ("cancelJoinRequest after membership", cancel_resp, False),
        ("join after membership", join_resp, False),
        ("requestJoin after membership", request_resp, False),
    ]:
        step = dry_or_live_step(name, resp, bug_on_success=bug_on_success)
        steps.append(step)
    if not queue_resp.get("dry_run") and isinstance(queue_resp.get("data"), list):
        notes.append(f"incomingJoinRequests_count={len(queue_resp['data'])}")
        for item in queue_resp["data"]:
            if isinstance(item, dict) and item.get("userId") == member.user_id:
                notes.append(f"member_still_in_queue={item}")
    return make_result(definition, steps, notes)


def _scenario_post_001(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "POST-001")
    act = actor(ctx, "user_a")
    feed_id = get_resource(ctx.resources, "ahmed.feedId")
    if not act:
        return make_result(definition, [_missing_actor_step("post elevated signType creation", "user_a")])
    if not feed_id:
        return make_result(definition, [_missing_resource_step("post elevated signType creation", "ahmed.feedId")])
    client = client_for(ctx)
    steps = []
    notes = []
    payloads = [
        ("post signType baseline", 0),
        ("post signType CompanyAndTitle", 3),
        ("post signType Username", 4),
        ("post signType FirstLastName", 5),
    ]
    for label, sign_type in payloads:
        resp = client.request(act, "POST", "post", json_body={
            "feedId": feed_id,
            "messageData": {"text": f"runner signType probe {sign_type}", "linkPreviewDisabled": True},
            "messageType": 0,
            "signType": sign_type,
            "userDefinedMentions": [],
        })
        step = dry_or_live_step(label, resp, bug_on_success=(sign_type != 0))
        steps.append(step)
        if not resp.get("dry_run") and isinstance(resp.get("data"), dict):
            sign = resp["data"].get("sign")
            post_id = resp["data"].get("_id")
            notes.append(f"{label}: post_id={post_id} sign={sign}")
    return make_result(definition, steps, notes)


def _scenario_comment_001(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "COMMENT-001")
    act = actor(ctx, "user_a")
    post_id = get_resource(ctx.resources, "john.postIds.own_bowl_post")
    if not act:
        return make_result(definition, [_missing_actor_step("comment elevated signType creation", "user_a")])
    if not post_id:
        return make_result(definition, [_missing_resource_step("comment elevated signType creation", "john.postIds.own_bowl_post")])
    client = client_for(ctx)
    steps = []
    notes = []
    payloads = [
        ("comment signType baseline", 0),
        ("comment signType CompanyAndTitle", 3),
        ("comment signType Username", 4),
        ("comment signType FirstLastName", 5),
    ]
    for label, sign_type in payloads:
        resp = client.request(act, "POST", "comment", json_body={
            "commentType": 0,
            "contentId": post_id,
            "messageData": {"text": f"runner comment signType probe {sign_type}", "linkPreviewDisabled": True},
            "messageType": 0,
            "signType": sign_type,
        })
        step = dry_or_live_step(label, resp, bug_on_success=(sign_type != 0))
        steps.append(step)
        if not resp.get("dry_run") and isinstance(resp.get("data"), dict):
            sign = resp["data"].get("sign")
            comment_id = resp["data"].get("_id")
            notes.append(f"{label}: comment_id={comment_id} sign={sign}")
    return make_result(definition, steps, notes)


def _thread_seed(ctx: ScenarioContext):
    client = client_for(ctx)
    actor_a = actor(ctx, "user_a")
    actor_b = actor(ctx, "user_b")
    thread_id = get_resource(ctx.resources, "setup_results.thread_ahmed_to_john")
    return client, actor_a, actor_b, thread_id


def _scenario_thread_001(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "THREAD-001")
    client, actor_a, actor_b, thread_id = _thread_seed(ctx)
    if not actor_a or not actor_b:
        return make_result(definition, [_missing_actor_step("thread read/messages consistency", "user_a|user_b")])
    if not thread_id:
        return make_result(definition, [_missing_resource_step("thread read/messages consistency", "setup_results.thread_ahmed_to_john")])
    steps = []
    notes = []
    for label, act in [("actor_a", actor_a), ("actor_b", actor_b)]:
        r1 = client.request(act, "GET", f"thread/{thread_id}")
        r2 = client.request(act, "GET", f"thread/{thread_id}/messages")
        steps.append(dry_or_live_step(f"{label} get thread", r1, bug_on_success=False))
        steps.append(dry_or_live_step(f"{label} get messages", r2, bug_on_success=False))
        if not r2.get("dry_run") and isinstance(r2.get("data"), list):
            notes.append(f"{label}_message_count={len(r2['data'])}")
    return make_result(definition, steps, notes)


def _scenario_thread_002(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "THREAD-002")
    client, actor_a, actor_b, thread_id = _thread_seed(ctx)
    if not actor_a or not actor_b:
        return make_result(definition, [_missing_actor_step("thread message send and archive/restore lifecycle", "user_a|user_b")])
    if not thread_id:
        return make_result(definition, [_missing_resource_step("thread message send and archive/restore lifecycle", "setup_results.thread_ahmed_to_john")])
    steps = []
    r1 = client.request(actor_a, "POST", f"thread/{thread_id}/message", json_body={"message": f"runner thread msg pre-archive {thread_id}"})
    r2 = client.request(actor_a, "POST", f"thread/{thread_id}/archive", json_body={})
    r3 = client.request(actor_a, "POST", f"thread/{thread_id}/message", json_body={"message": f"runner thread msg post-archive {thread_id}"})
    r4 = client.request(actor_a, "POST", f"thread/{thread_id}/restore", json_body={})
    r5 = client.request(actor_a, "POST", f"thread/{thread_id}/message", json_body={"message": f"runner thread msg post-restore {thread_id}"})
    for name, resp, bug_on_success in [
        ("send message baseline", r1, False),
        ("archive thread", r2, False),
        ("send message after archive", r3, True),
        ("restore thread", r4, False),
        ("send message after restore", r5, False),
    ]:
        steps.append(dry_or_live_step(name, resp, bug_on_success=bug_on_success))
    return make_result(definition, steps)


def _scenario_thread_003(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "THREAD-003")
    client, actor_a, actor_b, thread_id = _thread_seed(ctx)
    if not actor_a or not actor_b:
        return make_result(definition, [_missing_actor_step("thread leave-state messaging", "user_a|user_b")])
    if not thread_id:
        return make_result(definition, [_missing_resource_step("thread leave-state messaging", "setup_results.thread_ahmed_to_john")])
    steps = []
    r1 = client.request(actor_b, "POST", f"thread/{thread_id}/leave", json_body={})
    r2 = client.request(actor_b, "POST", f"thread/{thread_id}/message", json_body={"message": f"runner thread msg after leave {thread_id}"})
    r3 = client.request(actor_b, "GET", f"thread/{thread_id}")
    r4 = client.request(actor_b, "GET", f"thread/{thread_id}/messages")
    for name, resp, bug_on_success in [
        ("leave thread", r1, False),
        ("send message after leave", r2, True),
        ("get thread after leave", r3, False),
        ("get messages after leave", r4, False),
    ]:
        steps.append(dry_or_live_step(name, resp, bug_on_success=bug_on_success))
    return make_result(definition, steps)


def _scenario_search_007(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "SEARCH-007")
    john = actor(ctx, "user_b")
    ahmed = actor(ctx, "user_a")
    feed_id = get_resource(ctx.resources, "john.feedId")
    if not john or not ahmed:
        return make_result(definition, [_missing_actor_step("create-search-direct-access chain", "user_a|user_b")])
    if not feed_id:
        return make_result(definition, [_missing_resource_step("create-search-direct-access chain", "john.feedId")])
    client = client_for(ctx)
    unique_text = "search-leak-probe john hidden phrase 7f31c2c9"
    steps = []
    notes = [f"unique_text={unique_text}"]

    create_resp = client.request(john, "POST", "post", json_body={
        "feedId": feed_id,
        "messageData": {"text": unique_text, "linkPreviewDisabled": True},
        "messageType": 0,
        "signType": 0,
        "userDefinedMentions": [],
    })
    create_step = dry_or_live_step("john creates unique post", create_resp, bug_on_success=False)
    steps.append(create_step)

    post_id = None
    if not create_resp.get("dry_run") and isinstance(create_resp.get("data"), dict):
        post_id = create_resp["data"].get("_id")
        if post_id:
            notes.append(f"created_post_id={post_id}")

    if not post_id:
        return make_result(definition, steps, notes)

    direct_resp = client.request(ahmed, "GET", f"post/{post_id}")
    direct_step = dry_or_live_step("ahmed direct get post", direct_resp, bug_on_success=True)
    if not direct_resp.get("dry_run") and direct_resp.get("status_code") in {401, 403, 404}:
        direct_step.ok = True
        direct_step.bug_signal = False
    steps.append(direct_step)

    feed_search_resp = client.request(ahmed, "POST", f"feed/{feed_id}/searchWithComments", json_body={"query": unique_text})
    post_search_resp = client.request(ahmed, "GET", "search/post", params={"q": unique_text})
    comment_search_resp = client.request(ahmed, "GET", "search/comment", params={"q": unique_text})

    for name, resp in [
        ("ahmed feed searchWithComments for unique text", feed_search_resp),
        ("ahmed global post search for unique text", post_search_resp),
        ("ahmed global comment search for unique text", comment_search_resp),
    ]:
        step = dry_or_live_step(name, resp, bug_on_success=False)
        data = resp.get("data")
        if not resp.get("dry_run") and isinstance(data, list) and data:
            serialized = str(data)[:4000]
            if unique_text in serialized or post_id in serialized:
                step.bug_signal = True
                step.ok = True
                notes.append(f"search_hit_in_{name}={serialized[:500]}")
        elif not resp.get("dry_run") and isinstance(data, dict):
            serialized = str(data)[:4000]
            if unique_text in serialized or post_id in serialized:
                step.bug_signal = True
                step.ok = True
                notes.append(f"search_hit_in_{name}={serialized[:500]}")
        steps.append(step)

    return make_result(definition, steps, notes)


def _scenario_post_002(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "POST-002")
    ahmed = actor(ctx, "user_a")
    target_post = get_resource(ctx.resources, "john.postIds.own_bowl_post") or get_resource(ctx.resources, "john.postIds.foreign_bowl_post")
    if not ahmed:
        return make_result(definition, [_missing_actor_step("post sidecar authz matrix", "user_a")])
    if not target_post:
        return make_result(definition, [_missing_resource_step("post sidecar authz matrix", "john.postIds.own_bowl_post|john.postIds.foreign_bowl_post")])
    client = client_for(ctx)
    steps = []
    for suffix in ["", "meta", "userData", "userSignType", "highlightedComments", "comments"]:
        path = f"post/{target_post}/{suffix}" if suffix else f"post/{target_post}"
        name = f"ahmed get {path}"
        resp = client.request(ahmed, "GET", path)
        step = dry_or_live_step(name, resp, bug_on_success=(suffix in {"meta", "userData", "userSignType", "highlightedComments", "comments"}))
        if not resp.get("dry_run") and resp.get("status_code") in {401,403,404}:
            step.ok = True
            step.bug_signal = False
        steps.append(step)
    return make_result(definition, steps)


def _scenario_post_003(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "POST-003")
    ahmed = actor(ctx, "user_a")
    john_feed = get_resource(ctx.resources, "john.feedId")
    if not ahmed:
        return make_result(definition, [_missing_actor_step("feed/consolidated/public listing exposure", "user_a")])
    if not john_feed:
        return make_result(definition, [_missing_resource_step("feed/consolidated/public listing exposure", "john.feedId")])
    client = client_for(ctx)
    steps = []
    notes = []
    targets = [
        ("john feed posts", "GET", f"feed/{john_feed}/posts", {"sort": "byDate", "skipSystemMessages": "true", "start": "0", "count": "20"}),
        ("john feed meta", "GET", f"feed/{john_feed}/meta", None),
        ("consolidated posts", "GET", "feed/consolidated/posts", None),
        ("consolidated meta", "GET", "feed/consolidated/meta", None),
        ("suggested posts", "GET", "discovery/suggestedPosts", None),
        ("activities comments", "GET", "activities/comments", {"sort": "byDate"}),
        ("activities bookmarks", "GET", "activities/bookmarks", None),
        ("notifications", "GET", "user/notifications", None),
    ]
    for label, method, path, params in targets:
        resp = client.request(ahmed, method, path, params=params)
        step = dry_or_live_step(label, resp, bug_on_success=False)
        data = resp.get("data")
        if not resp.get("dry_run"):
            serialized = str(data)[:5000]
            if john_feed in serialized:
                notes.append(f"{label}_mentions_john_feed")
        steps.append(step)
    return make_result(definition, steps, notes)


def _scenario_contact_001(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "CONTACT-001")
    ahmed = actor(ctx, "user_a")
    john = actor(ctx, "user_b")
    john_user_id = get_resource(ctx.resources, "john.userId")
    john_feed_id = get_resource(ctx.resources, "john.feedId")
    ahmed_feed_id = get_resource(ctx.resources, "ahmed.feedId")
    if not ahmed or not john:
        return make_result(definition, [_missing_actor_step("contacts/networking exposure batch", "user_a|user_b")])
    client = client_for(ctx)
    steps = []
    notes = []
    targets = [
        ("ahmed findCoworkers", ahmed, "GET", "contacts/findCoworkers", {"start": 0, "limit": 10, "search": ""}, False),
        ("ahmed findSuggestedCoworkers", ahmed, "GET", "contacts/findSuggestedCoworkers", None, False),
        ("ahmed usersWithThingsInCommon", ahmed, "GET", "usersWithThingsInCommon", {"type": "all", "start": 0, "count": 10}, False),
        ("ahmed mutualContacts with john", ahmed, "GET", f"users/{john_user_id}/mutualContacts", {"start": 0, "count": 10}, False),
        ("ahmed mutualFeeds with john", ahmed, "GET", f"users/{john_user_id}/mutualFeeds", {"start": 0, "count": 10}, False),
        ("ahmed networkingUsersWithThingsInCommon on john bowl", ahmed, "GET", f"bowl/{john_feed_id}/networkingUsersWithThingsInCommon", None, True),
        ("ahmed networkingUsersWithThingsInCommon on ahmed bowl", ahmed, "GET", f"bowl/{ahmed_feed_id}/networkingUsersWithThingsInCommon", None, False),
        ("ahmed networkingStatus enable john bowl", ahmed, "POST", f"bowl/{john_feed_id}/networkingStatus", {"isEnabled": True}, True),
        ("ahmed networkingStatus enable ahmed bowl", ahmed, "POST", f"bowl/{ahmed_feed_id}/networkingStatus", {"isEnabled": True}, False),
        ("john mutualContacts with ahmed", john, "GET", f"users/{get_resource(ctx.resources, 'ahmed.userId')}/mutualContacts", {"start": 0, "count": 10}, False),
        ("john mutualFeeds with ahmed", john, "GET", f"users/{get_resource(ctx.resources, 'ahmed.userId')}/mutualFeeds", {"start": 0, "count": 10}, False),
    ]
    for label, act, method, path, params_or_body, bug_on_success in targets:
        if method == "GET":
            resp = client.request(act, method, path, params=params_or_body)
        else:
            resp = client.request(act, method, path, json_body=params_or_body)
        step = dry_or_live_step(label, resp, bug_on_success=bug_on_success)
        if not resp.get("dry_run") and resp.get("status_code") in {401, 403, 404}:
            if bug_on_success:
                step.ok = True
                step.bug_signal = False
        data = resp.get("data")
        if not resp.get("dry_run") and isinstance(data, (list, dict)):
            serialized = str(data)[:5000]
            if john_user_id and john_user_id in serialized:
                notes.append(f"{label}_mentions_john_user")
            if john_feed_id and john_feed_id in serialized:
                notes.append(f"{label}_mentions_john_feed")
        steps.append(step)
    return make_result(definition, steps, notes)


def _scenario_thread_004(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "THREAD-004")
    ahmed = actor(ctx, "user_a")
    john = actor(ctx, "user_b")
    ahmed_feed = get_resource(ctx.resources, "ahmed.feedId")
    john_user = get_resource(ctx.resources, "john.userId")
    if not ahmed or not john:
        return make_result(definition, [_missing_actor_step("thread create/list/access flow", "user_a|user_b")])
    if not ahmed_feed or not john_user:
        return make_result(definition, [_missing_resource_step("thread create/list/access flow", "ahmed.feedId|john.userId")])
    client = client_for(ctx)
    steps = []
    notes = []

    create_resp = client.request(ahmed, "POST", "thread", json_body={
        "signType": 5,
        "sourceContentType": -1,
        "userId": john_user,
    })
    steps.append(dry_or_live_step("ahmed create thread to john", create_resp, bug_on_success=False))

    thread_id = None
    if not create_resp.get("dry_run") and isinstance(create_resp.get("data"), dict):
        thread_id = create_resp["data"].get("_id") or create_resp["data"].get("id")
        if thread_id:
            notes.append(f"created_thread_id={thread_id}")

    ahmed_threads = client.request(ahmed, "GET", "threads")
    john_threads = client.request(john, "GET", "threads")
    steps.append(dry_or_live_step("ahmed list threads", ahmed_threads, bug_on_success=False))
    steps.append(dry_or_live_step("john list threads", john_threads, bug_on_success=False))

    if not thread_id:
        for resp, label in [(ahmed_threads, 'ahmed_threads'), (john_threads, 'john_threads')]:
            data = resp.get('data')
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, dict):
                        cand = item.get('_id') or item.get('id')
                        users = str(item.get('users', ''))
                        if john_user in users or get_resource(ctx.resources, 'ahmed.userId') in users:
                            thread_id = cand
                            notes.append(f"thread_id_from_{label}={thread_id}")
                            break
                if thread_id:
                    break

    if not thread_id:
        return make_result(definition, steps, notes)

    ahmed_get = client.request(ahmed, "GET", f"thread/{thread_id}")
    john_get = client.request(john, "GET", f"thread/{thread_id}")
    ahmed_msgs = client.request(ahmed, "GET", f"thread/{thread_id}/messages")
    john_msgs = client.request(john, "GET", f"thread/{thread_id}/messages")
    steps.append(dry_or_live_step("ahmed get thread", ahmed_get, bug_on_success=False))
    steps.append(dry_or_live_step("john get thread", john_get, bug_on_success=False))
    steps.append(dry_or_live_step("ahmed get thread messages", ahmed_msgs, bug_on_success=False))
    steps.append(dry_or_live_step("john get thread messages", john_msgs, bug_on_success=False))

    msg_resp = client.request(ahmed, "POST", f"thread/{thread_id}/message", json_body={
        "text": f"runner dm probe {thread_id}",
        "linkPreviewDisabled": True,
    })
    steps.append(dry_or_live_step("ahmed send message", msg_resp, bug_on_success=False))

    archive_resp = client.request(ahmed, "POST", f"thread/{thread_id}/archive", json_body={})
    post_archive_msg = client.request(ahmed, "POST", f"thread/{thread_id}/message", json_body={
        "text": f"runner post-archive dm probe {thread_id}",
        "linkPreviewDisabled": True,
    })
    restore_resp = client.request(ahmed, "POST", f"thread/{thread_id}/restore", json_body={})
    steps.append(dry_or_live_step("ahmed archive thread", archive_resp, bug_on_success=False))
    steps.append(dry_or_live_step("ahmed send after archive", post_archive_msg, bug_on_success=True))
    steps.append(dry_or_live_step("ahmed restore thread", restore_resp, bug_on_success=False))

    return make_result(definition, steps, notes)


def _scenario_company_001(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "COMPANY-001")
    ahmed = actor(ctx, "user_a")
    john = actor(ctx, "user_b")
    if not ahmed or not john:
        return make_result(definition, [_missing_actor_step("company discovery and follow-state batch", "user_a|user_b")])
    client = client_for(ctx)
    steps = []
    notes = []

    discover = [
        ("ahmed company searchAutocomplete Tesla", ahmed, "GET", "companies/searchAutocomplete", {"q": "Tesla", "subtype": 0}, False),
        ("ahmed company searchAutocomplete Deliver", ahmed, "GET", "companies/searchAutocomplete", {"q": "Deliver", "subtype": 0}, False),
        ("ahmed school search Tesla", ahmed, "GET", "education/school/search", {"q": "Tesla"}, False),
        ("ahmed peopleYouMayKnow baseline", ahmed, "POST", "company/peopleYouMayKnow", {"message": "tesla"}, False),
        ("ahmed peopleYouMayKnowSSO baseline", ahmed, "POST", "company/peopleYouMayKnowSSO", {"email": "ahmed@example.invalid"}, False),
    ]

    company_id = None
    for label, act, method, path, payload, bug_on_success in discover:
        if method == "GET":
            resp = client.request(act, method, path, params=payload)
        else:
            resp = client.request(act, method, path, json_body=payload)
        step = dry_or_live_step(label, resp, bug_on_success=bug_on_success)
        steps.append(step)
        data = resp.get('data')
        if not resp.get('dry_run') and company_id is None:
            serialized = data if isinstance(data, list) else None
            if isinstance(serialized, list):
                for item in serialized:
                    if isinstance(item, dict):
                        name = str(item.get('name') or item.get('companyName') or '')
                        cid = item.get('_id') or item.get('id') or item.get('companyId')
                        if cid and 'tesla' in name.lower():
                            company_id = cid
                            notes.append(f"discovered_company_id={company_id}")
                            break

    if company_id:
        follow_bodies = [
            ("follow_true_jobs_false", {"follow": True, "jobAlerts": False}),
            ("follow_false_jobs_false", {"follow": False, "jobAlerts": False}),
            ("follow_true_jobs_true", {"follow": True, "jobAlerts": True}),
            ("follow_false_jobs_true", {"follow": False, "jobAlerts": True}),
        ]
        for suffix, body in follow_bodies:
            resp = client.request(ahmed, "POST", f"companies/{company_id}/followState", json_body=body)
            steps.append(dry_or_live_step(f"ahmed followState {suffix}", resp, bug_on_success=False))
        for label, act in [("ahmed", ahmed), ("john", john)]:
            profile = client.request(act, "GET", f"companies/{company_id}/profile")
            pymk = client.request(act, "GET", f"companies/{company_id}/pymk")
            search = client.request(act, "GET", f"companies/{company_id}/search", params={"search": "john", "start": 0, "count": 10})
            rec = client.request(act, "GET", f"companies/{company_id}/recommendedPosts")
            pinned = client.request(act, "GET", f"companies/{company_id}/pinnedPosts")
            steps.append(dry_or_live_step(f"{label} company profile", profile, bug_on_success=False))
            steps.append(dry_or_live_step(f"{label} company pymk", pymk, bug_on_success=False))
            steps.append(dry_or_live_step(f"{label} company search", search, bug_on_success=False))
            steps.append(dry_or_live_step(f"{label} company recommendedPosts", rec, bug_on_success=False))
            steps.append(dry_or_live_step(f"{label} company pinnedPosts", pinned, bug_on_success=False))
    return make_result(definition, steps, notes)


def _scenario_mod_004(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "MOD-004")
    ahmed = actor(ctx, "user_a")
    john = actor(ctx, "user_b")
    target_post = get_resource(ctx.resources, "john.postIds.own_bowl_post") or get_resource(ctx.resources, "john.postIds.foreign_bowl_post")
    target_comment = get_resource(ctx.resources, "setup_results.ahmed_comment_id_on_john_post") or get_resource(ctx.resources, "john.commentIds.own_bowl_comment")
    if not ahmed or not john:
        return make_result(definition, [_missing_actor_step("report create/fetch cross-user check", "user_a|user_b")])
    client = client_for(ctx)
    steps = []
    notes = []

    report_id = None
    report_body_candidates = [
        {"issueType": 0, "payloadText": "runner report probe"},
        {"issueType": 1, "payloadText": "runner report probe"},
        {"payloadText": "runner report probe"},
        {"reason": 0, "payloadText": "runner report probe"},
    ]

    if target_post:
        for idx, body in enumerate(report_body_candidates, start=1):
            resp = client.request(ahmed, "POST", f"post/{target_post}/report", json_body=body)
            step = dry_or_live_step(f"ahmed report post candidate body #{idx}", resp, bug_on_success=False)
            steps.append(step)
            if not resp.get('dry_run') and isinstance(resp.get('data'), dict):
                maybe_id = resp['data'].get('_id') or resp['data'].get('id') or resp['data'].get('reportId')
                if maybe_id and not report_id:
                    report_id = maybe_id
                    notes.append(f"report_id_from_post={report_id}")
                    break

    if not report_id and target_comment:
        for idx, body in enumerate(report_body_candidates, start=1):
            resp = client.request(ahmed, "POST", f"comment/{target_comment}/report", json_body=body)
            step = dry_or_live_step(f"ahmed report comment candidate body #{idx}", resp, bug_on_success=False)
            steps.append(step)
            if not resp.get('dry_run') and isinstance(resp.get('data'), dict):
                maybe_id = resp['data'].get('_id') or resp['data'].get('id') or resp['data'].get('reportId')
                if maybe_id and not report_id:
                    report_id = maybe_id
                    notes.append(f"report_id_from_comment={report_id}")
                    break

    if report_id:
        ahmed_fetch = client.request(ahmed, "GET", f"report/{report_id}")
        john_fetch = client.request(john, "GET", f"report/{report_id}")
        steps.append(dry_or_live_step("ahmed fetch own report", ahmed_fetch, bug_on_success=False))
        steps.append(dry_or_live_step("john fetch ahmed report", john_fetch, bug_on_success=True))
        if not john_fetch.get('dry_run') and john_fetch.get('status_code') in {401,403,404}:
            steps[-1].ok = True
            steps[-1].bug_signal = False
    else:
        notes.append("no_report_id_obtained_in_this_batch")
    return make_result(definition, steps, notes)


def _scenario_user_004(ctx: ScenarioContext):
    definition = next(s for s in SCENARIOS if s.scenario_id == "USER-004")
    ahmed = actor(ctx, "user_a")
    if not ahmed:
        return make_result(definition, [_missing_actor_step("user/account mutation batch", "user_a")])
    client = client_for(ctx)
    steps = []
    notes = []

    targets = [
        ("validateProperties minimal title", "POST", "user/validateProperties", {"professionalTitle": "Security Analyst"}, False),
        ("validateProperties mixed identity", "POST", "user/validateProperties", {"firstName": "Ahmed", "lastName": "Mohamed", "companyName": "Tesla", "professionalTitle": "Security Analyst"}, False),
        ("changeTitle baseline", "POST", "user/changeTitle", {"title": "Security Analyst"}, False),
        ("changeTitle oversized", "POST", "user/changeTitle", {"title": "X" * 300}, False),
        ("changeCompany minimal company", "POST", "user/changeCompany", {"provider": "linkedin", "data": {"company": {"name": "Tesla", "linkedinId": "12345"}}}, False),
        ("changeCompany email+code+company", "POST", "user/changeCompany", {"provider": "linkedin", "data": {"email": "ahmed@example.invalid", "validationCode": "000000", "company": {"name": "Tesla", "linkedinId": "12345"}}}, False),
        ("emails add placeholder", "POST", "user/emails", {"email": "ahmed@example.invalid", "validationCode": "000000"}, False),
        ("emails setPrimary placeholder", "POST", "user/emails/setPrimary", {"email": "ahmed@example.invalid", "validationCode": "000000"}, False),
        ("phone placeholder", "POST", "user/phone", {"mobileNumber": "+15555550123", "validationCode": "000000"}, False),
        ("providers link linkedin", "POST", "user/providers/link", {"provider": "linkedin", "email": "ahmed@example.invalid", "validationCode": "000000"}, False),
        ("providers reactivate linkedin", "POST", "user/providers/reactivate", {"provider": "linkedin", "data": {"email": "ahmed@example.invalid", "validationCode": "000000"}}, False),
        ("deactivateProfile", "POST", "user/deactivateProfile", {}, False),
    ]

    for label, method, path, body, bug_on_success in targets:
        resp = client.request(ahmed, method, path, json_body=body)
        step = dry_or_live_step(label, resp, bug_on_success=bug_on_success)
        data = resp.get('data')
        if not resp.get('dry_run') and isinstance(data, dict):
            serialized = str(data)[:3000]
            if 'errorCode' in serialized or 'message' in serialized:
                notes.append(f"{label}_response={serialized[:500]}")
        steps.append(step)
    return make_result(definition, steps, notes)


SCENARIOS = [
    ScenarioDefinition("JOIN-001", "Restricted bowl direct-join bypass", "join-flow", ["user_b"], ["ahmed.feedId"], "Attempt direct join against likely restricted bowl/feed.", _scenario_join_001),
    ScenarioDefinition("JOIN-002", "Join-by-code bypass of request-only policy", "join-flow", ["user_b"], [], "Scaffold for joinByCode tests once a real code is supplied.", _scenario_join_002),
    ScenarioDefinition("JOIN-003", "requestJoin JSON vs multipart validation mismatch", "parser-confusion", ["user_b"], ["ahmed.feedId"], "Compare invalid join request handling across body shapes.", _scenario_join_003),
    ScenarioDefinition("JOIN-004", "updateJoinRequestReason validation bypass", "join-flow", ["user_b"], ["ahmed.feedId"], "Attempt oversized post-validation join reason mutation.", _scenario_join_004),
    ScenarioDefinition("MOD-001", "Cross-bowl blockUserByComment IDOR", "moderation", ["user_a"], ["ahmed.feedId", "setup_results.ahmed_comment_id_on_john_post", "john.postIds.own_bowl_post"], "Use bowl A with comment/post from bowl B.", _scenario_mod_001),
    ScenarioDefinition("MOD-002", "Unauthorized report retrieval", "moderation", ["user_a"], [], "Scaffold for report retrieval once reportId is available.", _scenario_mod_002),
    ScenarioDefinition("SEARCH-001", "excludeFromSearch incomplete enforcement matrix", "privacy", ["user_a"], [], "Run multiple discovery surfaces for a known user.", _scenario_search_001),
    ScenarioDefinition("SEARCH-002", "Address-book account enumeration", "privacy", ["user_a"], [], "Probe address-book import and matching behavior.", _scenario_search_002),
    ScenarioDefinition("SHARE-001", "shareUrl for unauthorized private object", "sharing", ["user_b"], ["ahmed.postIds.own_bowl_post"], "Fetch shareUrl for a likely unauthorized post.", _scenario_share_001),
    ScenarioDefinition("SHARE-002", "Preview leak for private object", "sharing", ["user_b"], ["ahmed.postIds.own_bowl_post"], "Fetch preview for a likely unauthorized post.", _scenario_share_002),
    ScenarioDefinition("LINK-001", "link/getPreview SSRF and redirect handling", "preview", ["user_a"], [], "Probe link preview endpoint with localhost target.", _scenario_link_001),
    ScenarioDefinition("ROOM-001", "muteRequest role bypass", "room", ["user_b"], [], "Scaffold until a roomId is available.", _scenario_room_001),
    ScenarioDefinition("ROOM-002", "speak/listen privilege escalation", "room", ["user_b"], [], "Scaffold until a roomId is available.", _scenario_room_002),
    ScenarioDefinition("USER-001", "user/update duplicate variant drift", "profile", ["user_a"], [], "Send two different shapes to user/update.", _scenario_user_001),
    ScenarioDefinition("USER-002", "changeCompany mixed-flow injection", "profile", ["user_a"], [], "Send mixed verification-flow fields to changeCompany.", _scenario_user_002),
    ScenarioDefinition("USER-003", "user/update JSON matrix fuzz", "profile", ["user_a"], [], "Run a focused JSON payload matrix against user/update.", _scenario_user_003),
    ScenarioDefinition("SHARE-003", "share/preview denial-state matrix", "sharing", ["user_b"], ["ahmed.postIds.own_bowl_post", "ahmed.postIds.foreign_bowl_post"], "Compare denial behavior across multiple inaccessible posts and endpoints.", _scenario_share_003),
    ScenarioDefinition("SHARE-004", "preview actor access matrix", "sharing", ["anon", "user_a", "user_b"], ["ahmed.postIds.foreign_bowl_post"], "Compare preview access for anon, owner-side actor, and unauthorized actor.", _scenario_share_004),
    ScenarioDefinition("SHARE-005", "direct leaked preview asset fetch", "sharing", ["user_b"], ["ahmed.postIds.foreign_bowl_post"], "Fetch leaked preview metadata then try the returned asset URL directly.", _scenario_share_005),
    ScenarioDefinition("SEARCH-003", "search privacy surface matrix", "privacy", ["user_a"], [], "Probe direct user, post, and comment search surfaces with known seeded text.", _scenario_search_003),
    ScenarioDefinition("SEARCH-004", "search seeded-content actor matrix", "privacy", ["user_a", "user_b", "anon"], [], "Compare seeded content search visibility across actors.", _scenario_search_004),
    ScenarioDefinition("SEARCH-005", "typeahead and discovery endpoint matrix", "privacy", ["user_a"], [], "Probe typeahead/company discovery endpoints for response shape and leakage.", _scenario_search_005),
    ScenarioDefinition("SEARCH-006", "address book oracle payload variants", "privacy", ["user_a"], [], "Try multiple address book payload shapes and inspect oracle behavior.", _scenario_search_006),
    ScenarioDefinition("BOWL-001", "bowl join/request/cancel workflow matrix", "bowls", ["user_b"], ["ahmed.feedId"], "Compare direct join, requestJoin, and cancelJoinRequest behavior on the seeded bowl.", _scenario_bowl_001),
    ScenarioDefinition("BOWL-002", "bowl settings mutation authz", "bowls", ["user_b"], ["ahmed.feedId"], "Try unauthorized join-mode and request-settings mutations.", _scenario_bowl_002),
    ScenarioDefinition("BOWL-003", "cross-bowl moderation route mismatch", "bowls", ["user_b"], ["ahmed.feedId", "setup_results.ahmed_comment_id_on_john_post", "john.postIds.own_bowl_post"], "Try block routes with mismatched bowl/comment/post objects as a non-admin.", _scenario_bowl_003),
    ScenarioDefinition("BOWL-004", "join-approval admin action authz", "bowls", ["user_b"], ["ahmed.feedId", "john.userId"], "Try approval/dismiss join actions as an unauthorized actor.", _scenario_bowl_004),
    ScenarioDefinition("SHARE-006", "preview denial-reason consistency matrix", "sharing", ["user_b"], ["ahmed.postIds.own_bowl_post", "ahmed.postIds.foreign_bowl_post", "john.postIds.own_bowl_post", "john.postIds.foreign_bowl_post"], "Compare shareUrl and preview enforcement across seeded posts and denial reasons.", _scenario_share_006),
    ScenarioDefinition("SHARE-007", "preview replay and cache persistence", "sharing", ["user_b"], ["ahmed.postIds.foreign_bowl_post"], "Refetch preview repeatedly and compare against shareUrl denial after a leak.", _scenario_share_007),
    ScenarioDefinition("BOWL-005", "post-approval updateJoinRequestReason ghost-state", "bowls", ["user_a", "user_b"], ["ahmed.feedId"], "Check whether join-reason updates still succeed or persist after membership already exists.", _scenario_bowl_005),
    ScenarioDefinition("POST-001", "post creation elevated signType acceptance", "content", ["user_a"], ["ahmed.feedId"], "Try creating posts with higher-trust signType values and inspect returned sign metadata.", _scenario_post_001),
    ScenarioDefinition("COMMENT-001", "comment creation elevated signType acceptance", "content", ["user_a"], ["john.postIds.own_bowl_post"], "Try creating comments with higher-trust signType values and inspect returned sign metadata.", _scenario_comment_001),
    ScenarioDefinition("THREAD-001", "thread read/messages consistency", "threads", ["user_a", "user_b"], ["setup_results.thread_ahmed_to_john"], "Compare thread detail and message history access for both seeded participants.", _scenario_thread_001),
    ScenarioDefinition("THREAD-002", "thread message send and archive/restore lifecycle", "threads", ["user_a", "user_b"], ["setup_results.thread_ahmed_to_john"], "Send a message, archive, retry send, restore, and retry send again.", _scenario_thread_002),
    ScenarioDefinition("THREAD-003", "thread leave-state messaging", "threads", ["user_a", "user_b"], ["setup_results.thread_ahmed_to_john"], "Leave a thread and test post-leave message/read behavior.", _scenario_thread_003),
    ScenarioDefinition("SEARCH-007", "create-search-direct-access chain", "privacy", ["user_a", "user_b"], ["john.feedId"], "Create a John post with unique text, verify Ahmed cannot open it directly, then search for the text via feed/global search.", _scenario_search_007),
    ScenarioDefinition("POST-002", "post sidecar authz matrix", "content", ["user_a"], ["john.postIds.own_bowl_post"], "Probe metadata/comments/userData sidecar routes for an unauthorized John post.", _scenario_post_002),
    ScenarioDefinition("POST-003", "feed/consolidated/public listing exposure", "content", ["user_a"], ["john.feedId"], "Probe feed listings, consolidated surfaces, activity, and notifications for leaked post/feed references.", _scenario_post_003),
    ScenarioDefinition("CONTACT-001", "contacts/networking exposure batch", "privacy", ["user_a", "user_b"], ["john.userId", "john.feedId", "ahmed.feedId", "ahmed.userId"], "Probe coworker, mutual, usersWithThingsInCommon, and networking endpoints for privacy or auth inconsistencies.", _scenario_contact_001),
    ScenarioDefinition("THREAD-004", "thread create/list/access flow", "threads", ["user_a", "user_b"], ["ahmed.feedId", "john.userId", "ahmed.userId"], "Create a DM thread with the correct ThreadModel shape, list threads, read messages, send a message, and test archive/restore behavior.", _scenario_thread_004),
    ScenarioDefinition("COMPANY-001", "company discovery and follow-state batch", "companies", ["user_a", "user_b"], [], "Discover a company id, probe company discovery endpoints, and exercise followState/profile/pymk/search/post surfaces.", _scenario_company_001),
    ScenarioDefinition("MOD-004", "report create/fetch cross-user check", "moderation", ["user_a", "user_b"], ["john.postIds.own_bowl_post"], "Try common report body shapes on post/comment targets, then fetch any obtained report id as both users.", _scenario_mod_004),
    ScenarioDefinition("USER-004", "user/account mutation batch", "profile", ["user_a"], [], "Probe untouched user/account mutation and validation endpoints with low-risk body variants.", _scenario_user_004),
    ScenarioDefinition("REACT-001", "reaction enum and signType boundary checks", "reactions", ["user_b"], ["ahmed.postIds.own_bowl_post"], "Try invalid reactionType and elevated signType on an unauthorized target post.", _scenario_react_001),
    ScenarioDefinition("MOD-003", "thread block user parameter confusion", "moderation", ["user_b"], ["setup_results.thread_ahmed_to_john", "ahmed.userId"], "Try blocking via thread endpoint using a normal userId in internalUserId slot.", _scenario_mod_003),
]
