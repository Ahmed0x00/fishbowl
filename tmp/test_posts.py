#!/usr/bin/env python3
"""
Simple test: Create a post as each user in their own bowl.
"""

import json
import urllib.request
import urllib.error
from pathlib import Path
from datetime import datetime, timezone

CREDENTIALS_PATH = Path(__file__).parent.parent / "data" / "credentials.json"
RESOURCES_PATH = Path(__file__).parent.parent / "data" / "resources_data.json"

def load_json(path):
    with open(path) as f:
        return json.load(f)

def make_request(url, method, headers, json_body=None):
    """Make an HTTP request and return the response."""
    data = json.dumps(json_body).encode() if json_body else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return {
                "status": resp.status,
                "ok": resp.status == 200,
                "body": json.loads(resp.read().decode()),
                "error": None
            }
    except urllib.error.HTTPError as e:
        body = {}
        if e.fp:
            try:
                body = json.loads(e.read().decode())
            except:
                body = {}
        return {
            "status": e.code,
            "ok": False,
            "body": body,
            "error": str(e)
        }
    except Exception as e:
        return {"status": None, "ok": False, "body": {}, "error": str(e)}

def create_post(base_url, actor, feed_id, message):
    """Create a post."""
    headers = {
        "User-Agent": actor.get("user_agent", "Fishbowl/6.30.0-767 (Android 30)"),
        "app-platform": "Android",
        "app-version": "6.30.0",
        "Content-Type": "application/json; charset=UTF-8",
        "session-key": actor["session-key"]
    }
    payload = {
        "feedId": feed_id,
        "messageData": {"text": message, "linkPreviewDisabled": True},
        "messageType": 0,
        "signType": 0,
        "userDefinedMentions": []
    }
    return make_request(f"{base_url}/post", "POST", headers, payload)

def get_test_feed(resources):
    """Get the shared test feed ID."""
    seed_data = resources.get("seed_data", {})
    # Try to get the active test feed
    if "active_test_feed" in seed_data and "feedId" in seed_data["active_test_feed"]:
        return seed_data["active_test_feed"]["feedId"]
    # Fallback to John's bowl
    if "john" in seed_data and "feedId" in seed_data["john"]:
        return seed_data["john"]["feedId"]
    return None

def main():
    credentials = load_json(CREDENTIALS_PATH)
    resources = load_json(RESOURCES_PATH)
    
    base_url = credentials["base_url"]
    users = credentials["users"]
    
    # Get the shared test feed
    test_feed = get_test_feed(resources)
    if not test_feed:
        print("ERROR: No test feed found in resources")
        return
    
    print(f"Testing with {len(users)} users")
    print(f"Using shared test feed: {test_feed}")
    print("=" * 60)
    
    results = {"actions": []}
    
    # Run workflow for each user (post in shared test feed)
    for user in users:
        print(f"\n--- Testing {user['name']} ---")
        user_bowl = test_feed
        
        # Create post
        message = f"Test post by {user['name']} at {datetime.now(timezone.utc).isoformat()}"
        create_resp = create_post(base_url, user, user_bowl, message)
        print(f"  Status: {create_resp['status']}, OK: {create_resp['ok']}")
        
        if create_resp["ok"] and "data" in create_resp["body"]:
            post_id = create_resp["body"]["data"].get("_id")
            print(f"  Post created: {post_id}")
            results["actions"].append({
                "actor": user["name"],
                "status": "SUCCESS",
                "post_id": post_id,
                "bowl": user_bowl
            })
        else:
            error_msg = create_resp.get("error") or create_resp["body"].get("message", "Unknown error")
            print(f"  Error: {error_msg}")
            results["actions"].append({
                "actor": user["name"],
                "status": "FAILED",
                "error": error_msg,
                "bowl": user_bowl
            })
    
    # Save results
    output_file = Path(__file__).parent.parent / "runs" / f"test_posts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\n{'=' * 60}")
    print(f"Results saved to: {output_file}")
    
    # Summary
    success = sum(1 for a in results["actions"] if a["status"] == "SUCCESS")
    failed = sum(1 for a in results["actions"] if a["status"] == "FAILED")
    skipped = sum(1 for a in results["actions"] if a["status"] == "SKIPPED")
    print(f"Summary: {success} succeeded, {failed} failed, {skipped} skipped")

if __name__ == "__main__":
    main()
