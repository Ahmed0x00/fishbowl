#!/usr/bin/env python3

import json
import requests
import sys

# Load credentials and resources
with open('data/credentials.json', 'r') as f:
    creds = json.load(f)

with open('data/resources_data.json', 'r') as f:
    resources = json.load(f)

# Get Ahmed's session key
ahmed_user = next(u for u in creds['users'] if 'Ahmed' in u['name'])
session_key = ahmed_user['session-key']
headers = {
    **creds['default_headers'],
    'session-key': session_key
}

# Get Ahmed's bowl feed ID
feed_id = resources['ahmed_create_post_in_own_bowl']['request']['json']['feedId']

# Create a unique post
unique_text = f"test post from runner {sys.argv[1] if len(sys.argv) > 1 else 'default'}"
post_data = {
    'feedId': feed_id,
    'messageData': {'text': unique_text, 'linkPreviewDisabled': True},
    'messageType': 0,
    'signType': 0,
    'userDefinedMentions': []
}

print(f"Creating post with text: {unique_text}")
print(f"Feed ID: {feed_id}")

response = requests.post(
    f"{creds['base_url']}/post",
    headers=headers,
    json=post_data,
    timeout=30
)

if response.status_code == 200:
    post_data = response.json()
    post_id = post_data['_id']
    print(f"✅ Created post: {post_id}")
    print(f"Text: {post_data['text']}")
    return post_id
else:
    print(f"❌ Failed to create post: {response.status_code}")
    print(response.text)
    sys.exit(1)