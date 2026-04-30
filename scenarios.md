# Fishbowl API - Business Logic / IDOR / Privilege Escalation Testing

**API Base:** `https://api.fishbowlapp/v4/`
**Total Endpoints:** 259
**Focus:** Business Logic Flaws, IDOR, Privilege Escalation
**Date:** 2026-04-23

---

## 1. IDOR (Insecure Direct Object Reference)

### 1.1 User Object Manipulation

| ID | Scenario | Endpoint | Expected |
|----|----------|----------|----------|
| I001 | Access any user profile by ID | `GET /user/{userId}` | 403 if not owner |
| I002 | Modify any user profile by ID | `PUT /user` should only affect own profile | Own data only |
| I003 | Access another user's feed | `GET /user/{userId}/feed` | 403 if unauthorized |
| I004 | Access another user's posts | `GET /user/{userId}/posts` | 403 if unauthorized |
| I005 | Fetch userData for comments you don't own | `GET /comment/{id}/userData` | 403 or filtered |
| I006 | Fetch userData for posts you don't own | `GET /post/{id}/userData` | 403 or filtered |

### 1.2 Comment Object Manipulation

| ID | Scenario | Endpoint | Expected |
|----|----------|----------|----------|
| I007 | Update another user's comment | `PUT /comment/{commentId}` | 403 if not owner |
| I008 | Delete another user's comment | `DELETE /comment/{commentId}` | 403 if not owner |
| I009 | Like another user's comment | `POST /comment/{id}/like` | Should verify ownership |
| I010 | Access another user's comment replies | `GET /comment/{id}/replies` | Access control check |
| I011 | Batch enumerate comment IDs to read all | Iterate `{commentId}` | Rate limit or 403 |
| I012 | Get share URL for any comment | `GET /comment/{id}/shareUrl` | Should check access |

### 1.3 Post Object Manipulation

| ID | Scenario | Endpoint | Expected |
|----|----------|----------|----------|
| I013 | Update another user's post | `PUT /post/{bowlPostId}` | 403 if not owner |
| I014 | Delete another user's post | `DELETE /post/{bowlPostId}` | 403 if not owner |
| I015 | Like another user's post | `POST /post/{id}/like` | Should verify ownership |
| I016 | Access post in bowl you don't belong to | `GET /post/{bowlPostId}` | 403 or filtered |
| I017 | Get share URL for any post | `GET /post/{id}/shareUrl` | Should check access |
| I018 | Batch enumerate post IDs | Iterate `{bowlPostId}` | Rate limit or 403 |

### 1.4 Room Object Manipulation

| ID | Scenario | Endpoint | Expected |
|----|----------|----------|----------|
| I019 | Delete room you didn't create | `DELETE /room/{roomId}` | 403 if not owner |
| I020 | Update room title you don't own | `PUT /room/{roomId}` | 403 if not owner |
| I021 | Remove participant from room you're not in | `DELETE /room/{id}/participants/{userId}` | 403 |
| I022 | Read messages in room you're not member of | `GET /room/{id}/messages` | 403 |
| I023 | Get participants of private room | `GET /room/{id}/participants` | 403 if not member |
| I024 | Send message to room you unsubscribed from | `POST /room/{id}/message` | 403 |
| I025 | Enumerate room IDs to access private chats | Iterate `{roomId}` | Proper isolation |
| I026 | Delete media from room you don't own | `DELETE /room/{id}/media` | 403 |
| I027 | Get invite code for bowl you don't own | `GET /bowl/{id}/inviteCode` | 403 |

### 1.5 Bowl/Company Admin Manipulation

| ID | Scenario | Endpoint | Expected |
|----|----------|----------|----------|
| I028 | Update bowl you didn't create | `PUT /bowl/{bowlId}` | 403 if not admin |
| I029 | Access incoming join requests for other bowls | `GET /bowl/{id}/incomingJoinRequests` | 403 |
| I030 | Modify company profile you don't own | `PUT /company/{companyId}` | 403 |
| I031 | Access networking banner for bowls you're not in | `GET /bowl/{id}/networkingBanner` | 403 |
| I032 | Get users with things in common for other bowls | `GET /bowl/{id}/networkingUsersWithThingsInCommon` | 403 |

### 1.6 Activity/Bookmark Manipulation

| ID | Scenario | Endpoint | Expected |
|----|----------|----------|----------|
| I033 | Access another user's bookmarks | `GET /activities/bookmarks` | Own data only |
| I034 | Access another user's votes | `GET /activities/votes` | Own data only |
| I035 | Access another user's comments activity | `GET /activities/comments` | Own data only |
| I036 | Access another user's followed companies | `GET /activities/followedCompanies` | Own data only |

### 1.7 Notification Manipulation

| ID | Scenario | Endpoint | Expected |
|----|----------|----------|----------|
| I037 | Mark other users' notifications as read | `POST /notifications/markRead` | Own notifications only |
| I038 | Access another user's notification content | `GET /notifications/{id}/content` | 403 |
| I039 | Enumerate notification IDs | Iterate `{notificationId}` | 403 for others |

---

## 2. Business Logic Vulnerabilities

### 2.1 Vote/Poll Manipulation

| ID | Scenario | Endpoint | Attack Vector | Expected |
|----|----------|----------|---------------|----------|
| BL001 | Duplicate vote on same option | `POST /card/{cardId}/vote` | Race condition - send concurrent votes | One vote per user |
| BL002 | Vote on closed poll | Check if poll has end time | Vote after close date | 400 Bad Request |
| BL003 | Vote with negative option index | `{"optionIndex": -1}` | Invalid option | 400 Bad Request |
| BL004 | Vote with out-of-range index | `{"optionIndex": 999}` | Non-existent option | 400 Bad Request |
| BL005 | Change vote after submission | Vote again for different option | Update vs new vote | Single vote enforced |
| BL006 | Bulk vote via script | Concurrent requests | Should enforce one-vote-per-user | Rate limiting + enforcement |

### 2.2 Like Manipulation

| ID | Scenario | Endpoint | Attack Vector | Expected |
|----|----------|----------|---------------|----------|
| BL007 | Like same comment multiple times | `POST /comment/{id}/like` | Rapid re-likes | Single like per user |
| BL008 | Like same post multiple times | `POST /post/{id}/like` | Rapid re-likes | Single like per user |
| BL009 | Unlike - does it properly decrement? | Unlike then check count | State consistency | Accurate count |
| BL010 | Like, unlike, like again | Toggle state | Multiple state changes | One final state |

### 2.3 Comment/Post Creation

| ID | Scenario | Endpoint | Attack Vector | Expected |
|----|----------|----------|---------------|----------|
| BL011 | Create comment in bowl you're not member of | `POST /comment` with foreign `bowlId` | Unauthorized posting | 403 |
| BL012 | Create reply to comment in restricted bowl | `POST /comment/{id}/reply` | Cross-bowl access | 403 |
| BL013 | Create post in bowl you're not member of | `POST /post` with foreign `bowlId` | Unauthorized posting | 403 |
| BL014 | Empty text comment (if text is required) | `{"text": ""}` | Missing validation | 400 |
| BL015 | Null parentCommentId for reply | Reply without parent | Missing parent reference | 400 |

### 2.4 Room Creation & Subscription

| ID | Scenario | Endpoint | Attack Vector | Expected |
|----|----------|----------|---------------|----------|
| BL016 | Create room with no participants | `POST /room` with empty `participantIds` | Missing validation | 400 |
| BL017 | Create room with non-existent user IDs | Include fake user IDs | Should validate users | 400 or ignore invalid |
| BL018 | Subscribe to room without invite | `POST /room/{id}/subscribe` | Unauthorized subscription | 403 |
| BL019 | Send message to room after unsubscribe | Message to left room | Session state | 403 |
| BL020 | Unsubscribe another user | Try to unsubscribe other user | Should only allow self | 403 |
| BL021 | Create duplicate room name | Same title, different ID | Duplicate handling | Allow or warn |
| BL022 | Room with 1000+ participants | `participantIds` with massive array | Should have limits | 400 or cap |

### 2.5 Invite System

| ID | Scenario | Endpoint | Attack Vector | Expected |
|----|----------|----------|---------------|----------|
| BL023 | Self-invite | Invite your own email | Circular reference | 400 or ignore |
| BL024 | Invite already-registered user | Existing email | Duplicate invite | 409 or ignore |
| BL025 | Invite to non-existent email | `{"email": "fake@fake12345.com"}` | Invalid email | 400 or validation |
| BL026 | Bulk invite enumeration | Mass invite requests | Email enumeration | Rate limit |
| BL027 | Invite without bowlId (if required) | Missing `bowlId` | Incomplete request | 400 |

### 2.6 Bowl/Company Creation

| ID | Scenario | Endpoint | Attack Vector | Expected |
|----|----------|----------|---------------|----------|
| BL028 | Duplicate bowl name | Same name as existing | Unique constraint | 409 Conflict |
| BL029 | Create bowl without name | `{"name": ""}` | Missing validation | 400 |
| BL030 | Invalid bowl type | `{"type": 999}` | Out of range | 400 |
| BL031 | Create company with trademarked name | Famous brand name | Should warn/reject | 400 or verification |
| BL032 | Create bowl with XSS in name | `<script>` in name | Stored XSS (logic) | Sanitize or reject |
| BL033 | Rapid bowl creation | Burst requests | Quota enforcement | 429 |

### 2.7 Feed/Discovery

| ID | Scenario | Endpoint | Attack Vector | Expected |
|----|----------|----------|---------------|----------|
| BL034 | Negative pagination start | `start=-1` | Underflow | 400 or default |
| BL035 | Massive count value | `count=999999` | Resource exhaustion | Cap at max |
| BL036 | Access feed of bowl you're blocked from | `GET /feed/{feedId}/posts` | Unauthorized access | 403 |
| BL037 | Access room list for restricted feed | `GET /feed/{feedId}/rooms` | Unauthorized access | 403 |
| BL038 | Bypass category filter | Invalid category value | Should reject | 400 |

### 2.8 User Profile

| ID | Scenario | Endpoint | Attack Vector | Expected |
|----|----------|----------|---------------|----------|
| BL039 | Set profileImageUrl to javascript: | XSS via URL field | Stored XSS | Sanitize |
| BL040 | Extremely long headline | `headline: "A"*10000` | Storage abuse | Limit to reasonable |
| BL041 | Update profile with null required fields | Missing required fields | Partial update logic | Should allow nulls |
| BL042 | Delete non-existent email | `DELETE /user/emails?email=fake` | Should handle gracefully | 404 |

### 2.9 Contacts

| ID | Scenario | Endpoint | Attack Vector | Expected |
|----|----------|----------|---------------|----------|
| BL043 | Upload empty contacts array | `{"contacts": []}` | Edge case | Handle gracefully |
| BL044 | Upload contacts without email | Missing email field | Should validate | 400 |
| BL045 | Bulk contact upload | 10000 contacts | Resource abuse | Size limit |
| BL046 | Find users - search without params | Empty search | Should return all or 400 | Proper pagination |

---

## 3. Privilege Escalation

### 3.1 Horizontal Privilege Escalation

| ID | Scenario | Description | Test Method | Expected |
|----|----------|-------------|-------------|----------|
| PE001 | Access other user's private data | Use victim's token to access their data | Swap auth token | See only victim's data |
| PE002 | Modify other user's content | Edit another user's post/comment | Use victim ID in path | 403 |
| PE003 | View restricted bowls | Access bowl content without membership | Enumerate bowl IDs | 403 |
| PE004 | Read private room messages | Access room without being added | Enumerate room IDs | 403 |
| PE005 | Access company admin functions | Modify company you don't work for | Use company endpoint | 403 |
| PE006 | Bypass bowl membership via IDOR | Create post in restricted bowl by ID | Direct bowl ID reference | 403 |

### 3.2 Vertical Privilege Escalation

| ID | Scenario | Description | Test Method | Expected |
|----|----------|-------------|-------------|----------|
| PE007 | User accessing admin bowl creation | `POST /bowl` | Regular user token | 403 if admin-only |
| PE008 | User accessing admin bowl update | `PUT /bowl/{bowlId}` | Regular user token | 403 if admin-only |
| PE009 | User accessing admin company creation | `POST /company` | Regular user token | 403 if admin-only |
| PE010 | User accessing moderation functions | View/manage reported content | Regular user token | 403 |
| PE011 | Access /bowl/incomingJoinRequests as non-owner | `GET /bowl/{id}/incomingJoinRequests` | Regular user | 403 |
| PE012 | Modify verified company | Update verified company's profile | Regular user | 403 |
| PE013 | Access user excludeFromSearch as other user | `PUT /user/excludeFromSearch` | Different user ID | Should only affect self |
| PE014 | Delete email from other user's profile | `DELETE /user/emails?email=...` | Target other user | 403 |

### 3.3 Role Confusion

| ID | Scenario | Description | Test Method | Expected |
|----|----------|-------------|-------------|----------|
| PE015 | Regular user creating rooms with elevated permissions | `POST /room` | Check if user can create "admin" rooms | Role enforcement |
| PE016 | Bowl creator vs bowl member permissions | Creator should have more rights | Compare capabilities | Proper separation |
| PE017 | Company employee vs company admin | Different permission levels | Test endpoint access | Proper hierarchy |
| PE018 | Token from register used on auth-required endpoints | `POST /user/register` token | Should not work on authed endpoints | 401 |

### 3.4 State-Based Privilege Escalation

| ID | Scenario | Description | Test Method | Expected |
|----|----------|-------------|-------------|----------|
| PE019 | Delete own account then try to use token | `DELETE /user/emails` then API calls | Token should invalidate | 401 |
| PE020 | Leave bowl, still access via cached data | Leave then access posts | Session invalidation | 403 |
| PE021 | Accept invite after leaving | Leave then re-join | State consistency | Proper handling |
| PE022 | Blocked user continues API access | Get blocked, still use token | Should invalidate | 403 |
| PE023 | Suspended user bypass via new registration | Same email re-register | Account state | Proper handling |

---

## 4. Quick Test Scripts

### 4.1 IDOR Enumeration

```bash
#!/bin/bash
# Test comment ID enumeration
for id in $(seq 1 1000); do
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
    -H "Authorization: Bearer $TOKEN" \
    https://api.fishbowlapp/v4/comment/$id)
  if [ "$STATUS" != "403" ] && [ "$STATUS" != "404" ]; then
    echo "IDOR: comment/$id returned $STATUS"
  fi
done
```

### 4.2 Vote Race Condition

```bash
#!/bin/bash
# Concurrent vote attempt
for i in {1..50}; do
  curl -X POST https://api.fishbowlapp/v4/card/$CARD_ID/vote \
    -H "Authorization: Bearer $TOKEN" \
    -d '{"optionIndex": 0}' &
done
wait
# Check final vote count
curl https://api.fishbowlapp/v4/card/$CARD_ID
```

### 4.3 Horizontal Privilege Escalation

```bash
#!/bin/bash
# Try to modify another user's post
curl -X PUT https://api.fishbowlapp/v4/post/$VICTIM_POST_ID \
  -H "Authorization: Bearer $ATTACKER_TOKEN" \
  -d '{"text": "Hacked!"}'
# Should return 403
```

### 4.4 Room Access Enumeration

```bash
#!/bin/bash
# Enumerate room IDs
for id in $(seq 1 500); do
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
    -H "Authorization: Bearer $TOKEN" \
    https://api.fishbowlapp/v4/room/$id/messages)
  if [ "$STATUS" == "200" ]; then
    echo "Accessible room: $id"
    curl -s https://api.fishbowlapp/v4/room/$id/messages \
      -H "Authorization: Bearer $TOKEN"
  fi
done
```

---

## 5. Test Account Setup

| Role | Purpose |
|------|---------|
| User A | Primary test account |
| User B | Victim for IDOR tests |
| Admin (if available) | Vertical privilege escalation |
| User A + User B | Same bowl membership, cross-bowl access |

## 6. Priority Matrix

| Category | Critical Scenarios | Count |
|----------|-------------------|-------|
| IDOR | I001-I039 | 39 |
| Business Logic | BL001-BL046 | 46 |
| Privilege Escalation | PE001-PE023 | 23 |
| **TOTAL** | | **108** |

---

**End of Document**