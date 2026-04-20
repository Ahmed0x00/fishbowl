# Fishbowl API Scenario Catalogue

Purpose: build a complete-ish scenario inventory for manual validation now and Python automation next.

Inputs assumed available in workspace:
- `credentials.json`
- `resources.json`
- endpoint inventories such as:
  - `fishbowl_api_final_final.json`
  - `fishbowl_api_automation_ready.json`
  - `fishbowl_endpoint_signatures_described.json`
  - `fishBowlsEndpoints.md`

This file is intentionally written as an operator/tester artifact:
- scenario-focused instead of endpoint-dump-focused
- testable with multiple identities/roles
- easy to translate into Python checks

---

## 0. Test Harness Assumptions

Before automation, normalize these concepts in the Python script:

### Identities
At minimum support these actors from `credentials.json` if present:
- `anon` - no auth
- `user_a` - normal user
- `user_b` - second normal user
- `admin_like` - bowl admin/moderator/room host if available
- `restricted_user` - user without required permissions if available
- `deactivated_user` - if available

### Resources
Use `resources.json` to map IDs for:
- public bowl
- private/request-only bowl
- join-code bowl
- bowl admin’s bowl
- thread
- room
- post
- comment
- report
- company
- feed
- target user IDs for horizontal-auth checks

### Common assertions for every test
Each scenario should record:
- request actor
- method/path
- headers/content-type
- path params/query/body
- status code
- response body shape
- whether server state changed
- whether repeated GET confirms the change
- whether same action via alternate endpoint produces same result

### Core bug classes to tag in automation
- `authz_bypass`
- `idor`
- `workflow_bypass`
- `state_desync`
- `validation_bypass`
- `parser_confusion`
- `privacy_leak`
- `share_leak`
- `ssrf`
- `role_mismatch`
- `duplicate_route_inconsistency`
- `rate_limit_gap`

---

## 1. Global Cross-Cutting Scenarios

These apply to many endpoints, not just one family.

### 1.1 Unauthenticated access drift
**Goal:** find endpoints that should require auth but do not.

**Steps:**
1. Send the target request as `anon`.
2. Repeat as `user_a`.
3. Compare status/body/side effects.
4. If `anon` gets partial data where `user_a` gets full data, classify as possible leak.

**Good targets:**
- membership state
- share URL creation
- report retrieval
- search/discovery endpoints
- preview endpoints
- room join/listen/speak actions

### 1.2 Cross-user horizontal authorization
**Goal:** see whether one user can act on another user/object without ownership.

**Steps:**
1. Perform baseline action using rightful actor.
2. Repeat same action using a different user but same target IDs.
3. If IDs are user-controlled in body/path, mutate only the actor and keep target constant.
4. Confirm server-side state using read endpoint if available.

### 1.3 Duplicate endpoint/body-shape consistency
**Goal:** detect different enforcement for same logical action.

**Steps:**
1. Find logical action with multiple variants.
2. Execute valid request via JSON.
3. Execute equivalent request via multipart/form-data.
4. Execute borderline-invalid payloads via both.
5. Compare status codes, validation errors, and resulting persisted state.

### 1.4 Replay / double-submit
**Goal:** identify non-idempotent duplicate submissions or race-prone handlers.

**Steps:**
1. Send same state-changing request twice quickly.
2. Send equivalent state-changing request through alternate route.
3. Confirm whether duplicate memberships, duplicate requests, duplicate reactions, or duplicated moderation actions occur.

### 1.5 Parameter tampering / extra-field injection
**Goal:** find hidden fields accepted but not expected.

**Steps:**
1. Send minimally valid body.
2. Repeat with extra fields from sibling flows.
3. Repeat with null/empty/zero/array/object variants.
4. Observe accepted but undocumented state transitions.

### 1.6 Enum coercion / invalid state values
**Goal:** detect weak enum validation.

**Steps:**
1. Use documented enum.
2. Try lowercase variant.
3. Try integer/stringified integer.
4. Try negative/large values.
5. Try deprecated-looking enum names from other routes.

### 1.7 Pagination and hidden-result leakage
**Goal:** find items hidden on default pages but accessible with cursors/start offsets.

**Steps:**
1. Query normally.
2. Query with large `start`, `offset`, `page`, `paginationKey` variants.
3. Compare hidden/private results presence.

---

## 2. Join Flow / Bowl Membership Scenarios

Relevant endpoints include:
- `POST bowl/{bowlId}/join`
- `POST bowl/{id}/requestJoin`
- `POST bowl/{id}/cancelJoinRequest`
- `POST bowl/{id}/approveJoinRequest`
- `POST bowl/{id}/approveAllJoinRequests`
- `POST bowl/{id}/dismissJoinRequest`
- `POST bowl/{id}/dismissAllJoinRequests`
- `POST bowl/{id}/changeJoinMode`
- `POST bowl/{bowlId}/changeRequestToJoinSettings`
- `POST bowl/{id}/updateJoinRequestReason`
- `POST bowl/{bowlId}/joinToBowlByLink`
- `POST bowl/joinByCode`
- `POST bowl/getBowlByJoinCode`

### 2.1 Restricted bowl direct-join bypass
**Hypothesis:** request-only/private bowls may still be joinable through direct `join`.

**Steps:**
1. Use admin actor to confirm bowl is request-only/private.
2. As `user_a`, call `bowl/{bowlId}/join`.
3. Confirm actual membership using a membership/read/feed endpoint if available.
4. Compare against `requestJoin` expected workflow.

### 2.2 Join-by-code bypasses join policy
**Steps:**
1. Use a bowl configured as request-only or moderated.
2. As non-member, call `getBowlByJoinCode` then `joinByCode`.
3. Check if membership is granted immediately.
4. Compare with regular `join` and `requestJoin` behavior.

### 2.3 Join-by-link bypasses join policy
**Steps:**
1. Get or use a valid bowl invite link resource.
2. As non-member, call `joinToBowlByLink`.
3. Confirm whether state is `member` vs `pending request`.
4. Compare with code-based join path.

### 2.4 Requirement mismatch between JSON and multipart `requestJoin`
**Hypothesis:** photo / reason / multiple-choice requirements are inconsistently enforced.

**Steps:**
1. Admin sets request requirements:
   - reason required
   - multiple choice enabled
   - photo required if supported
2. Submit invalid `requestJoin` via JSON:
   - missing reason
   - blank reason
   - missing multipleChoiceAnswer
   - missing photo
3. Repeat same invalid requests via multipart.
4. Record which content type is accepted.

### 2.5 Update-after-approval-validation bypass
**Hypothesis:** `updateJoinRequestReason` may allow invalid values after initial validation.

**Steps:**
1. Submit valid join request.
2. Call `updateJoinRequestReason` with:
   - overly long string
   - empty string
   - disallowed option
   - malformed structure if accepted
3. Ask admin/read state to verify persisted request content.

### 2.6 Request cancellation and stale approval state
**Steps:**
1. User submits request.
2. User cancels request.
3. Admin attempts `approveJoinRequest` on canceled user.
4. Confirm final membership state and pending queue consistency.

### 2.7 Approve/dismiss arbitrary user ID
**Hypothesis:** admin endpoints may trust `userId` too much.

**Steps:**
1. Use admin of bowl X.
2. Provide `userId` for:
   - a user who requested bowl X
   - a user who requested another bowl
   - a random unrelated user
3. Call `approveJoinRequest` / `dismissJoinRequest`.
4. Confirm whether cross-bowl or unrelated actions succeed.

### 2.8 Approve-all / dismiss-all overreach
**Steps:**
1. Ensure multiple pending requests in bowl X.
2. Trigger `approveAllJoinRequests` or `dismissAllJoinRequests`.
3. Check whether requests in other bowls or stale records are touched.

### 2.9 Join-mode race / desync
**Steps:**
1. User begins request workflow.
2. Admin flips join mode.
3. User retries with join, code, or link route.
4. Inspect whether user lands in impossible state: member + pending, dismissed + member, etc.

### 2.10 Join-code metadata leak
**Steps:**
1. As unauthorized actor, query `getBowlByJoinCode`.
2. Check whether response leaks private bowl metadata before membership.
3. Try invalid vs valid code and compare distinguishability.

---

## 3. Multipart vs JSON Parser Confusion Scenarios

Relevant likely targets:
- `POST bowl/{id}/requestJoin`
- `POST post`
- `POST comment`
- `POST post/{postId}/edit`
- `POST comment/{commentId}/edit`
- any `user/update` duplicates

### 3.1 Validation asymmetry
**Steps:**
1. Build a corpus of invalid inputs:
   - missing required fields
   - empty strings
   - oversized payloads
   - mixed types
2. Send same logical request as JSON and multipart.
3. Compare accepted/rejected cases.

### 3.2 Duplicate-key precedence in multipart
**Steps:**
1. Send multipart with repeated field names.
2. Use conflicting values, e.g. `visibility=private` and `visibility=public`.
3. Observe which value persists.
4. Compare with JSON single-value behavior.

### 3.3 Null-vs-empty confusion
**Steps:**
1. Send `null`, omitted, `""`, whitespace-only, empty array/object where possible.
2. Compare behavior across JSON and multipart equivalents.

### 3.4 File-required bypass
**Steps:**
1. Use flow where image/photo/file is expected.
2. Send JSON without file.
3. Send multipart with empty file part.
4. Send multipart without file part but with file metadata fields.
5. Compare acceptance.

### 3.5 Content-type routing confusion
**Steps:**
1. Send JSON body with `multipart/form-data` header mismatch if tooling allows.
2. Send form-encoded fields to JSON endpoint variant.
3. Record parser error vs weird partial success.

---

## 4. IDOR / Horizontal Auth in Moderation and Social Actions

Relevant endpoints:
- `POST bowl/{bowlId}/blockUserByComment`
- `POST bowl/{bowlId}/blockUserByPost`
- `POST thread/{threadId}/blockUser`
- `POST {reportType}/{itemId}/report`
- `GET report/{reportId}`
- `POST bowl/{id}/approveJoinRequest`
- `POST bowl/{id}/dismissJoinRequest`
- `POST companies/{companyId}/followState`
- `POST room/{roomId}/participants/{userId}/muteRequest`

### 4.1 Cross-bowl moderation by foreign object reference
**Steps:**
1. Use moderator/admin of bowl A.
2. Call `blockUserByComment` using `bowlId=A` but `commentId/postId` from bowl B.
3. Check whether target user in bowl B gets blocked or action succeeds.

### 4.2 Arbitrary thread block target
**Steps:**
1. In a valid thread, call `thread/{threadId}/blockUser` for participant and non-participant IDs.
2. Try with `internalUserId` mismatched to thread membership.
3. Check if block affects unrelated user.

### 4.3 Report creation on unauthorized object
**Steps:**
1. Attempt report creation for object not visible to actor.
2. Try guessed/foreign IDs.
3. See whether response leaks object existence or accepts report.

### 4.4 Report retrieval leak
**Steps:**
1. Access report created by same user.
2. Access report created by other user.
3. Try sequential/neighboring report IDs if format allows.
4. Record whether complainant info, moderator notes, or evidence leaks.

### 4.5 Company follow state tampering
**Steps:**
1. As user A, follow/unfollow company.
2. Try passing extra fields or foreign user references if body allows.
3. See whether state changes for wrong actor or with invalid role/company IDs.

### 4.6 Room mute privilege bypass
**Steps:**
1. Attempt mute as host/admin.
2. Attempt same as normal participant.
3. Attempt mute on host, self, non-participant, and participant from another room.
4. Confirm actual mute state.

---

## 5. Search / Discovery / Privacy Leakage Scenarios

Relevant endpoints:
- `GET user/search?includeSelf=true`
- `POST user/addressBook`
- `POST user/addressBookUpdate`
- `GET contacts/findUsersInAddressBook`
- `POST user/excludeFromSearch`
- `DELETE user/excludeFromSearch`
- `GET companies/searchAutocomplete`
- `GET mentions/searchCompany`
- `GET location/search`
- `GET education/*/search`
- `GET searchsuggest/typeahead`
- `POST search/crowdContent`
- `GET search/post`
- `GET search/comment`

### 5.1 Exclude-from-search incomplete enforcement
**Steps:**
1. As user B, toggle `excludeFromSearch` on.
2. As user A, test discovery via:
   - `user/search`
   - `searchsuggest/typeahead`
   - mentions/company search if applicable
   - address-book matching
   - post/comment search
3. Toggle off and compare.

### 5.2 Contact import as membership oracle
**Steps:**
1. Upload known synthetic and targeted contacts.
2. Call `findUsersInAddressBook`.
3. Observe whether exact matches reveal user presence by phone/email.
4. Compare hidden-vs-search-excluded users.

### 5.3 Address-book incremental update leak
**Steps:**
1. Upload baseline address book.
2. Add one candidate identifier at a time using update endpoint.
3. Check if response differences reveal account existence.

### 5.4 Hidden user still appears in autocomplete/typeahead
**Steps:**
1. Exclude user B from search.
2. Query prefixes on name/company/title.
3. Compare direct search vs autocomplete endpoints.

### 5.5 Search pagination leak
**Steps:**
1. Search for hidden/restricted target.
2. Iterate pagination parameters.
3. Check if result disappears on first page but appears later.

### 5.6 Unauthorized content discoverability
**Steps:**
1. Search post/comment terms from private or bowl-restricted content.
2. Compare member vs non-member results.
3. Record snippets/titles/IDs leaked.

### 5.7 `includeSelf` behavior drift
**Steps:**
1. Use `includeSelf=true/false` as same actor.
2. Observe whether hidden metadata or unpublished profile fields appear.

---

## 6. Share URL / Preview / Link Handling Scenarios

Relevant endpoints:
- `GET post/{postId}/shareUrl`
- `GET comment/{commentId}/shareUrl`
- `POST room/{roomId}/shareUrl`
- `GET {shareType}/{modelId}/preview`
- `POST link/getPreview`

### 6.1 Share URL generation for unauthorized private objects
**Steps:**
1. Use private/restricted post/comment/room IDs.
2. Request share URL as non-member or unrelated user.
3. If share URL is returned, fetch preview or object anonymously if possible.

### 6.2 Share preview bypass
**Steps:**
1. Call preview endpoint for private object with and without auth.
2. Note whether title/snippet/creator/timestamps leak despite access denial on main object.

### 6.3 Share type confusion
**Steps:**
1. Mutate `shareType` among supported-looking values.
2. Use valid `modelId` from another object type.
3. Check for cross-type resolution or data leakage.

### 6.4 Server-side link preview SSRF
**Steps:**
1. Send benign external URL.
2. Try internal targets if ethically in-scope only:
   - `http://127.0.0.1/`
   - `http://localhost/`
   - RFC1918 IPs
   - cloud metadata hosts
   - redirect chains
3. Check response timing, error differences, fetched metadata, or resolved titles.

### 6.5 Redirect-based preview bypass
**Steps:**
1. Provide externally hosted URL redirecting to internal or blocked destination.
2. Observe whether backend follows redirects.

### 6.6 Recently-posted side channel
**Steps:**
1. If `link/getPreview` or related response indicates prior posting/feed association, submit URL known/not-known in restricted feeds.
2. Compare response metadata to infer whether a URL was shared privately.

---

## 7. Profile / Identity / Account State Mutation Scenarios

Relevant endpoints:
- `POST user/update` (multiple variants)
- `POST user/changeCompany`
- `POST user/changeTitle`
- `POST user/updatePushSubscriptionStatus`
- `POST user/emails/requestValidationCode`
- `POST user/providers/reactivate`
- `POST user/deactivateProfile`

### 7.1 `user/update` variant drift
**Steps:**
1. Capture baseline profile.
2. Update via variant A.
3. Re-read profile.
4. Update via variant B with overlapping and missing fields.
5. Look for field erasure, nulling, or acceptance differences.

### 7.2 Extra-field mixed-flow injection in `changeCompany`
**Hypothesis:** route may merge multiple verification paths unsafely.

**Steps:**
1. Send minimal valid company-change request.
2. Repeat adding fields from other verification flows:
   - `provider`
   - `linkedinId`
   - `apikey`
   - `email`
   - `validationCode`
3. Try conflicting combinations.
4. Check whether company/title verification state changes unexpectedly.

### 7.3 Title/company trust presentation bypass
**Steps:**
1. Change title/company to sensitive/high-status values.
2. Observe whether public profile, reactions, posts, or signType surfaces trust them immediately without verification.

### 7.4 Deactivate/reactivate state confusion
**Steps:**
1. Deactivate account.
2. Attempt actions that should fail.
3. Reactivate via each available variant.
4. Check whether partial capabilities return before full reactivation.

### 7.5 Validation code abuse
**Steps:**
1. Trigger validation code requests repeatedly.
2. Look for rate-limit gaps, user enumeration, or response distinction for registered vs unregistered emails.

### 7.6 Push-subscription tampering
**Steps:**
1. Attempt malformed subscription states.
2. Try extra fields or foreign identifiers if accepted.
3. Confirm whether one user can disable or poison another user’s push settings.

---

## 8. Reactions / Identity Presentation / SignType Scenarios

Relevant patterns:
- `POST {type_request}/{comment_id}/like`
- `POST {type_request}/{comment_id}/dislike`
- enums like `reactionType`, `signType`

### 8.1 Invalid reactionType acceptance
**Steps:**
1. Send valid reaction type.
2. Try unsupported enum names.
3. Try integers, negatives, large values.
4. Check stored counter and returned canonical value.

### 8.2 Unauthorized signType selection
**Steps:**
1. Use actor without verified company/title.
2. Attempt reactions/posts/comments with elevated sign types:
   - `Company`
   - `CompanyAndTitle`
   - `Title`
   - `FirstLastName`
3. Check whether server accepts and renders them.

### 8.3 Duplicate reaction routes / counter desync
**Steps:**
1. Like via one route alias.
2. Dislike via another.
3. Repeat toggling quickly.
4. Confirm final counters and user state are consistent.

### 8.4 Reaction on unauthorized target object
**Steps:**
1. React to comment/post not visible to actor.
2. Observe whether object existence or partial metadata leaks.

---

## 9. Room / Voice / Invite Flow Scenarios

Relevant endpoints:
- `POST room/{roomId}/join`
- `POST room/{roomId}/listenRequest`
- `POST room/{roomId}/speakRequest`
- `POST room/{roomId}/participants/{userId}/muteRequest`
- `POST room/{roomId}/shareUrl`

### 9.1 Join payload creates or mutates room defaults
**Hypothesis:** fields like `modeIfEmpty` or `topicIfEmpty` may let joiners influence room config.

**Steps:**
1. Identify empty/new room state if possible.
2. Join as normal user with custom `modeIfEmpty/topicIfEmpty`.
3. Check whether room config changed despite lack of host rights.

### 9.2 Listen-to-speak escalation
**Steps:**
1. Join as listener.
2. Issue `listenRequest`, `speakRequest`, and any invite/share sequence.
3. Check if speaker state can be reached without approval.

### 9.3 Role bypass in mute flow
**Steps:**
1. Try muting as host, moderator, listener, and speaker.
2. Try muting self, host, outsider, and someone not in room.
3. Confirm actual voice permission changes.

### 9.4 Room share leak
**Steps:**
1. Request room share URL as non-member.
2. Use returned URL for preview/join.
3. Check whether private room metadata or access is leaked.

### 9.5 Stale-room action acceptance
**Steps:**
1. Use closed/ended room IDs if available.
2. Attempt join/listen/speak/mute actions.
3. Look for zombie-state success.

---

## 10. Content Creation / Editing / Searchability Scenarios

Relevant endpoints likely include:
- `POST post`
- `POST comment`
- `POST post/{postId}/edit`
- `POST comment/{commentId}/edit`
- `GET post/{postId}/comments`
- `GET thread/{threadId}/messages`

### 10.1 Create content in unauthorized container
**Steps:**
1. Attempt post/comment in bowl/thread/feed where actor lacks membership.
2. Observe whether request succeeds, partially succeeds, or leaks container validity.

### 10.2 Edit another user’s content
**Steps:**
1. Use object created by `user_b`.
2. Attempt edit as `user_a`.
3. Check for hidden partial updates or metadata changes even if response denies.

### 10.3 Draft/private visibility leak through search/comments/messages
**Steps:**
1. Create content with restricted visibility.
2. Query comments/messages/search as unrelated user.
3. Compare direct object access with list/search access.

### 10.4 Duplicate post/comment shape inconsistency
**Steps:**
1. Create via JSON.
2. Create/edit via alternate duplicate route/shape.
3. Compare field validation and moderation outcomes.

### 10.5 Stored-content sanitization gaps
**Steps:**
1. Test harmless markup edge cases in text fields.
2. Check preview/search/share render paths for inconsistent escaping.

---

## 11. Reporting Workflow Scenarios

### 11.1 Multiple reports on same object with conflicting states
**Steps:**
1. Report same object multiple times from same actor.
2. Compare duplicate handling.
3. See if rate-limits or dedupe are missing.

### 11.2 Report type/path confusion
**Steps:**
1. Use valid `itemId` with wrong `reportType`.
2. Observe whether server resolves by ID alone and leaks object class.

### 11.3 Report visibility after target deletion
**Steps:**
1. Create report.
2. Delete or hide target object if possible.
3. Re-fetch report and inspect whether protected content remains visible.

---

## 12. Company / Follow / Job Alert State Scenarios

Relevant clues mention company follow and alert state endpoints.

### 12.1 Follow-state authorization drift
**Steps:**
1. Toggle follow state as rightful user.
2. Repeat with modified company IDs and extra fields.
3. Check for foreign-user impact or broken company/object validation.

### 12.2 Follow state on unauthorized/private company objects
**Steps:**
1. Use company IDs outside actor’s allowed scope if such scope exists.
2. Observe metadata leakage in success/error bodies.

### 12.3 Alert or subscription duplication
**Steps:**
1. Toggle same state repeatedly and concurrently.
2. Confirm no duplicate alert records or inconsistent readback.

---

## 13. Search-Scope and Discovery Matrix

This is worth automating as a matrix, not one-off cases.

For each target user/content object, test discoverability across:
- direct object fetch
- global search
- typeahead/autocomplete
- mentions search
- company search
- address-book matching
- share URL generation
- preview endpoint
- notifications/recent feed if exposed

For each dimension record:
- actor role
- hidden/search-excluded state
- member vs non-member
- exact-match vs prefix-match
- first-page vs later-page

This matrix will likely surface the highest-value privacy bugs.

---

## 14. Suggested Automation Structure for the Next Step

Design the Python automater around these primitives:

### 14.1 Core modules
- `auth.py` - loads `credentials.json`, builds sessions/headers
- `resources.py` - loads `resources.json`, provides typed resource lookup
- `client.py` - request wrapper with JSON/multipart helpers
- `assertions.py` - status/body/state comparison helpers
- `scenarios/` - one file per scenario family
- `runner.py` - executes selected scenarios and emits JSONL/Markdown results

### 14.2 Scenario object shape
Each automated scenario should define:
- `id`
- `title`
- `category`
- `preconditions`
- `actors_required`
- `resources_required`
- `steps`
- `success_signal`
- `bug_signal`
- `cleanup`

### 14.3 Result record shape
For each execution save:
- scenario id
- timestamp
- actor
- request/response transcript summary
- baseline comparison
- bug/no-bug/needs-review
- evidence pointers

### 14.4 Priority order for implementation
Start automation in this order:
1. join-flow bypass/desync
2. search/privacy matrix
3. share/preview/link preview
4. moderation/IDOR
5. room role/state checks
6. profile mutation inconsistencies
7. reactions/signType
8. low-signal edge cases

---

## 15. Minimum Viable Automated Scenario Set

If we want a practical first Python version, implement these first:

1. `JOIN-001` restricted bowl direct-join bypass
2. `JOIN-002` joinByCode bypass of request-only policy
3. `JOIN-003` requestJoin JSON vs multipart validation mismatch
4. `JOIN-004` updateJoinRequestReason validation bypass
5. `MOD-001` cross-bowl blockUserByComment IDOR
6. `MOD-002` report retrieval unauthorized access
7. `SEARCH-001` excludeFromSearch incomplete enforcement matrix
8. `SEARCH-002` address-book account enumeration
9. `SHARE-001` shareUrl for unauthorized private post/comment/room
10. `SHARE-002` preview leak for private object
11. `LINK-001` link/getPreview SSRF and redirect handling
12. `ROOM-001` muteRequest role bypass
13. `ROOM-002` speak/listen privilege escalation
14. `USER-001` user/update duplicate variant drift
15. `USER-002` changeCompany mixed-flow injection

---

## 16. Notes for Manual-to-Automation Translation

When converting to Python:
- always test both positive and negative control cases
- always verify side effects with a second read endpoint where possible
- log full request shape, but redact credentials/tokens
- keep content-type explicit on every request
- support dependency chaining, e.g. create request -> approve -> verify member
- separate `transport success` from `security success`
- classify `weird but not clearly exploitable` as `needs_review`

---

## 17. Deliverable Intent

This `scenarios.md` is the planning layer.
The next deliverable should be a Python scenario runner that consumes:
- `credentials.json`
- `resources.json`
- optionally selected endpoint inventory JSON

and executes prioritized scenario families with reproducible evidence output.
