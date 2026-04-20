from fishbowl_runner.auth import build_actors
from fishbowl_runner.resources import flatten_resources, get_resource


def test_build_actors_basic():
    creds = {
        "users": [
            {"name": "Alice", "id": "1", "session-key": "s1"},
            {"name": "Bob", "id": "2", "session-key": "s2"},
        ]
    }
    actors = build_actors(creds)
    assert actors["user_a"].name == "Alice"
    assert actors["user_b"].name == "Bob"
    assert actors["anon"].session_key is None


def test_flatten_resources_seed_data():
    raw = {
        "seed_data": {
            "ahmed": {"feedId": "f1", "postIds": {"own_bowl_post": "p1"}},
        },
        "setup_results": {"thread_ahmed_to_john": "t1"},
    }
    flat = flatten_resources(raw)
    assert get_resource(flat, "ahmed.feedId") == "f1"
    assert get_resource(flat, "ahmed.postIds.own_bowl_post") == "p1"
    assert get_resource(flat, "setup_results.thread_ahmed_to_john") == "t1"
