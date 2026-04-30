#!/usr/bin/env python3
"""
Run the post-create/like/delete workflow across all users.
Creates a post as each user, has all other users like it, then deletes it.
"""

import json
import urllib.request
import urllib.error
from pathlib import Path
from datetime import datetime, timezone

CREDENTIALS_PATH = Path(__file__).parent.parent / "data" / "credentials.json"
RESOURCES_PATH = Path(__file__).parent.parent / "data" / "resources_data.json"
OUTPUT_DIR = Path(__file__).parent.parent / "runs"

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

def like_post(base_url, actor, post_id):
    """Like a post."""
    headers = {
        "User-Agent": actor.get("user_agent", "Fishbowl/6.30.0-767 (Android 30)"),
        "app-platform": "Android",
        "app-version": "6.30.0",
        "Content-Type": "application/json; charset=UTF-8",
        "session-key": actor["session-key"]
    }
    payload = {"reactionType": 0, "signType": 0}
    return make_request(f"{base_url}/post/{post_id}/like", "POST", headers, payload)

def delete_post(base_url, actor, post_id):
    """Delete a post."""
    headers = {
        "User-Agent": actor.get("user_agent", "Fishbowl/6.30.0-767 (Android 30)"),
        "app-platform": "Android",
        "app-version": "6.30.0",
        "Content-Type": "application/json; charset=UTF-8",
        "session-key": actor["session-key"]
    }
    return make_request(f"{base_url}/post/{post_id}", "DELETE", headers)

def get_user_points(base_url, actor):
    """Get user points."""
    headers = {
        "User-Agent": actor.get("user_agent", "Fishbowl/6.30.0-767 (Android 30)"),
        "app-platform": "Android",
        "app-version": "6.30.0",
        "session-key": actor["session-key"]
    }
    try:
        return make_request(f"{base_url}/user/{actor['id']}/points", "GET", headers)
    except Exception as e:
        return {"status": None, "ok": False, "body": {}, "error": str(e)}

def main():
    credentials = load_json(CREDENTIALS_PATH)
    resources = load_json(RESOURCES_PATH)
    
    base_url = credentials["base_url"]
    users = credentials["users"]
    # Try active_test_feed first, then fall back to John's bowl (which had multiple members)
    feed_id = resources.get("active_test_feed", {}).get("feedId")
    if not feed_id:
        # Fall back to John's bowl: "Testing John" - had both John and Ahmed as members
        feed_id = "69e575de1abc9b71e449b9e7"
        print(f"Using fallback feed (John's bowl): {feed_id}")
    else:
        print(f"Using active_test_feed: {feed_id}")
    
    print(f"Using feed: {feed_id}")
    print(f"Testing with {len(users)} users")
    
    results = {"actions": [], "points": []}
    
    # Get initial points for all users
    print("\n--- Getting initial points ---")
    for user in users:
        resp = get_user_points(base_url, user)
        points = resp["body"].get("points", "N/A") if resp["ok"] else "ERROR"
        print(f"  {user['name']}: {points} points")
        results["points"].append({
            "name": user["name"],
            "id": user["id"],
            "status": resp["status"],
            "ok": resp["ok"],
            "points": points,
            "body": resp["body"]
        })
    
    # Run workflow for each user
    for user in users:
        print(f"\n--- Workflow for {user['name']} ---")
        
        # Create post
        message = f"Workflow test post by {user['name']} at {datetime.now(timezone.utc).isoformat()}"
        create_resp = create_post(base_url, user, feed_id, message)
        print(f"  Create post: status={create_resp['status']}, ok={create_resp['ok']}")
        
        action = {
            "step": "create_post",
            "actor": user["name"],
            "status": create_resp["status"],
            "ok": create_resp["ok"],
            "message": create_resp.get("error") or (create_resp["body"].get("message") if not create_resp["ok"] else None)
        }
        
        if create_resp["ok"] and "data" in create_resp["body"]:
            post_id = create_resp["body"]["data"].get("_id")
            action["post_id"] = post_id
            print(f"  Post ID: {post_id}")
            
            # Have all other users like the post
            for liker in users:
                if liker["id"] == user["id"]:
                    continue  # Skip self
                
                like_resp = like_post(base_url, liker, post_id)
                print(f"  Like by {liker['name']}: status={like_resp['status']}, ok={like_resp['ok']}")
                
                results["actions"].append({
                    "step": "like_post",
                    "actor": liker["name"],
                    "target_author": user["name"],
                    "post_id": post_id,
                    "status": like_resp["status"],
                    "ok": like_resp["ok"],
                    "message": like_resp.get("error") or (like_resp["body"].get("message") if not like_resp["ok"] else None)
                })
            
            # Delete post
            delete_resp = delete_post(base_url, user, post_id)
            print(f"  Delete post: status={delete_resp['status']}, ok={delete_resp['ok']}")
            
            results["actions"].append({
                "step": "delete_post",
                "actor": user["name"],
                "post_id": post_id,
                "status": delete_resp["status"],
                "ok": delete_resp["ok"],
                "message": delete_resp.get("error") or (delete_resp["body"].get("message") if not delete_resp["ok"] else None)
            })
        
        results["actions"].append(action)
    
    # Get final points
    print("\n--- Getting final points ---")
    for user in users:
        resp = get_user_points(base_url, user)
        points = resp["body"].get("points", "N/A") if resp["ok"] else "ERROR"
        print(f"  {user['name']}: {points} points")
        results["points"].append({
            "name": user["name"],
            "id": user["id"],
            "status": resp["status"],
            "ok": resp["ok"],
            "points": points,
            "body": resp["body"],
            "note": "final"
        })
    
    # Write results
    OUTPUT_DIR.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_path = OUTPUT_DIR / f"post-workflow-{stamp}.json"
    
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\nResults written to: {output_path}")
    print(f"Total actions: {len(results['actions'])}")
    
    # Summary
    successful_creates = sum(1 for a in results["actions"] if a["step"] == "create_post" and a["ok"])
    successful_likes = sum(1 for a in results["actions"] if a["step"] == "like_post" and a["ok"])
    successful_deletes = sum(1 for a in results["actions"] if a["step"] == "delete_post" and a["ok"])
    
    print(f"\nSummary:")
    print(f"  Successful creates: {successful_creates}/{len(users)}")
    print(f"  Successful likes: {successful_likes}")
    print(f"  Successful deletes: {successful_deletes}")
    
    return 0 if successful_creates == len(users) else 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
