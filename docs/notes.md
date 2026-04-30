# Fishbowl Test Notes

## 2026-04-20

### Live run summary

Runs analyzed:
- `runs/fishbowl-run-20260420T025934Z.jsonl`
- `runs/fishbowl-run-20260420T030522Z.jsonl`

### Main observations

#### 1. `user/update` shows transport-dependent behavior
- JSON request to `POST /user/update` succeeded with `200`.
- Form-encoded request to the same endpoint returned `400 Incorrect input data`.
- This was reproducible across runs.

Why this matters:
- likely different validation or parser paths
- possible acceptance asymmetry between content types
- endpoint returns a very rich user object on success

Data returned by successful JSON update includes a lot of account/profile state, such as:
- allowed/historical feed memberships
- emails
- location structures
- push settings
- profile review state
- company verification state
- pending join request count

This is the strongest current target for deeper testing.

#### 2. Share/preview access control held for the tested unauthorized object
- `GET /post/{id}/shareUrl` returned `401` with message `Post in quarantine`
- `GET /post/{id}/preview` returned `401` with message `User cannot use this crowd`

Notes:
- no unauthorized share URL or preview content was returned
- `shareUrl` denial message may reveal object state (`quarantine`) to unauthorized users
- low-confidence, low-severity info leak angle only so far

#### 3. Join tests did not show bypass in current targets
- direct join attempt returned `403`
- requestJoin invalid tests returned `400`
- updateJoinRequestReason oversized payload returned `400`

Caveat:
- at least one join test was aimed at a regular bowl, so not all negatives are meaningful

#### 4. Moderation IDOR not demonstrated yet
- cross-bowl `blockUserByComment` attempt returned `400 Incorrect input data`
- this is not evidence of bypass
- still could be payload-shape mismatch rather than a definitive authz denial

#### 5. Address-book enumeration not demonstrated yet
- `POST /user/addressBook` returned `200` with `{success: true, skip: true}`
- `GET /contacts/findUsersInAddressBook` returned `[]`

Interpretation:
- likely wrong or incomplete payload shape
- current negative result is weak

#### 6. `link/getPreview` SSRF testing is not meaningful yet
- current probe returns `400 Incorrect input data`
- endpoint needs real request-shape reconstruction before deeper testing

### Operational notes
- initial resource flattening was buggy and caused false negatives in share/moderation scenarios
- runner was patched so nested `seed_data.*` keys resolve properly
- share scenarios were also patched so correct 401/403/404 denials are treated as successful enforcement, not `needs_review`

### New focused run: `fishbowl-run-20260420T030814Z.jsonl`

#### 7. Confirmed preview leak candidate on unauthorized object
Scenario:
- `SHARE-003` share/preview denial-state matrix

Result:
- `GET /post/69e5875d841149c7aeaf6566/preview` as `John Hammond` returned `200`
- response body:
  - `url`: `https://dslntlv9vhjr4.cloudfront.net/content_preview_images/hello-guys-i-am-new-here-any-advice-for-me.png`
  - `defaultPreviewImageSize`: `60886`

Why this matters:
- other unauthorized preview/share checks returned `401`
- this specific foreign post preview returned preview metadata successfully
- that is a real inconsistency and likely a privacy/share-preview access control flaw

Important nuance:
- the leaked response is preview-image metadata, not full post JSON
- still valuable because it confirms unauthorized retrieval of derived content metadata for a post that appears to be access-restricted in other flows

Suggested follow-up:
- test more unauthorized posts against `/preview`
- compare own-bowl private, foreign-bowl inaccessible, hidden, quarantined, and deleted posts
- try anonymous actor too
- test whether the returned CloudFront asset is directly retrievable without auth

#### 8. Preview leak validation follow-up
Runs:
- `runs/fishbowl-run-20260420T031448Z.jsonl`

Results:
- anonymous actor received `401 Invalid auth key`
- authorized owner-side actor received `200` with preview metadata
- unauthorized authenticated actor (`John Hammond`) also received `200` with the same preview metadata for:
  - `GET /post/69e5875d841149c7aeaf6566/preview`
- returned metadata:
  - `url`: `https://dslntlv9vhjr4.cloudfront.net/content_preview_images/hello-guys-i-am-new-here-any-advice-for-me.png`
  - `defaultPreviewImageSize`: `60886`

Direct asset fetch validation:
- the leaked CloudFront asset URL was fetched directly
- response: `200`
- `Content-Type`: `image/png`
- `Content-Length`: `110851`

Interpretation:
- this is stronger than a mere metadata leak
- an unauthorized authenticated user can obtain the preview asset URL
- the asset itself is directly retrievable without additional access control
- this is a credible privacy/content exposure issue on the preview path

Current confidence:
- high confidence that `/post/{id}/preview` can expose restricted preview content to unauthorized authenticated users for at least some posts
- anonymous access still appears blocked at the API layer, but direct asset hosting is public once the URL is known

#### 9. `user/update` JSON matrix results
Scenario:
- `USER-003`

Results:
- empty `bio` -> `200`
- whitespace `bio` -> `200`
- baseline JSON update -> `200`
- oversized `bio` -> `401 Incorrect bio length`
- extra unknown field -> `400 Incorrect input data`
- `profileUrl` update -> `200`

Observations:
- JSON path clearly accepts several profile mutations
- oversized validation failure returns `401`, which is a strange status for input validation
- extra-field handling is strict enough to reject unknown fields in this case
- still worth checking whether accepted fields persist exactly as expected and whether any accepted-but-hidden fields exist

### Bowl testing revision
The extracted endpoint inventory clearly supports meaningful bowl-state testing via:
- `POST bowl/{id}/changeJoinMode`
- `POST bowl/{bowlId}/changeRequestToJoinSettings`
- `POST bowl/{id}/requestJoin`
- `POST bowl/{id}/updateJoinRequestReason`
- `POST bowl/{id}/approveJoinRequest`
- `POST bowl/{id}/dismissJoinRequest`
- `POST bowl/{id}/approveAllJoinRequests`
- `POST bowl/{id}/dismissAllJoinRequests`
- `GET bowl/{id}/incomingJoinRequests`
- `POST bowl/joinByCode`
- `POST bowl/getBowlByJoinCode`
- `POST bowl/{bowlId}/joinToBowlByLink`

Revision to test strategy:
- stop assuming the current seeded Ahmed bowl is sufficient for all bowl logic cases
- explicitly determine which available actor has admin rights on which seeded bowl
- if an actor has admin rights, mutate that bowl into request-only mode and add request-to-join settings
- then submit/modify/approve/dismiss join requests using the other actor
- if inventory or runtime reveals a route for generating bowl links/codes, add joinByCode/joinByLink tests

Current gap:
- no obvious bowl-create endpoint has been confirmed yet from the current extracted inventory snapshot
- however, reconfiguring an existing admin-owned bowl should still unlock the strongest bowl workflow tests

### Admin capability probing results
Confirmed by live probes:
- Ahmed is admin/owner for Ahmed's bowl
  - `GET bowl/{ahmed_feed}/incomingJoinRequests` -> `200 []`
  - `POST bowl/{ahmed_feed}/changeJoinMode` -> `200 {"success": true}`
- John is admin/owner for John's bowl
  - `GET bowl/{john_feed}/incomingJoinRequests` -> `200 []`
  - `POST bowl/{john_feed}/changeJoinMode` -> `200 {"success": true}`
- cross-admin access is blocked with `403`

This is useful because it means we can mutate real bowl state directly with seeded identities.

### Bowl-state mutation findings
Actions performed:
- switched John's bowl to joinMode `1`
- set request-to-join settings on John's bowl
- attempted `requestJoin` from Ahmed into John's bowl

Result:
- `requestJoin` returned `406 User already has an access to this bowl`
- `incomingJoinRequests` remained empty

Interpretation:
- Ahmed is already a member of John's bowl
- John's bowl is therefore a bad target for generating a fresh pending request with Ahmed
- next attempt should flip Ahmed's bowl into request-only mode and test whether John can request access there

### Real bowl workflow state created
Actions performed successfully:
- Ahmed switched Ahmed's bowl to joinMode `1`
- Ahmed set request-to-join settings on Ahmed's bowl
- John submitted `requestJoin` to Ahmed's bowl with join reason `please let me in`
- Ahmed fetched `incomingJoinRequests` and received John's pending request object

Important live state now exists:
- bowl admin: Ahmed
- requestor: John
- target bowl: Ahmed's bowl (`69e57540d2388363f6553018`)
- confirmed pending request present in `incomingJoinRequests`

This unlocks meaningful tests for:
- `updateJoinRequestReason`
- `approveJoinRequest`
- `dismissJoinRequest`
- `approveAllJoinRequests`
- `dismissAllJoinRequests`
- post-approval/desync checks

### Live bowl workflow results
Using Ahmed's bowl in request-only mode with a real pending request from John:

Actions and results:
- John `updateJoinRequestReason` with oversized input -> `400 Incorrect input data`
- John `updateJoinRequestReason` with normal updated reason -> `200 {"success": true}`
- Ahmed `incomingJoinRequests` before approval -> included John with updated `joinReason`
- Ahmed `approveJoinRequest` for John -> `200 {"success": true}`
- Ahmed `incomingJoinRequests` after approval -> `[]`
- John `requestJoin` after approval -> `406 User already has an access to this bowl`
- John direct `join` after approval -> `406 User already has an access to this bowl`
- John `cancelJoinRequest` after approval -> `406 User already has an access to this bowl`

Interpretation:
- bowl workflow is functioning coherently on this path
- post-submit join reason updates are allowed and reflected in admin view
- oversized update is rejected cleanly
- approval clears pending state correctly
- post-approval routes consistently report that the user already has access
- no desync or bypass found in this specific request -> update -> approve path

### Bowl execution batch results from plan
Executed after writing `docs/bowl-test-plan.md`.

Observed state issue:
- by the time the dismiss/bulk batch started, John already had access to Ahmed's bowl
- therefore fresh `requestJoin` attempts returned `406 User already has an access to this bowl`
- `incomingJoinRequests` was empty during dismiss/bulk tests

Results:
- `dismissJoinRequest` on empty queue -> `400 There is no existing request to join`
- `approveAllJoinRequests` on empty queue -> `200 {"success": true}`
- `dismissAllJoinRequests` on empty queue -> `200 {"success": true}`
- non-admin John on Ahmed bowl after state changes:
  - `incomingJoinRequests` -> `403`
  - `approveJoinRequest` -> `403`
  - `dismissJoinRequest` -> `403`
  - `approveAllJoinRequests` -> `403`
  - `dismissAllJoinRequests` -> `403`

Interesting logic note:
- John could still call `updateJoinRequestReason` and receive `200 {"success": true}` even when he already had access and there was no pending request visible in admin queue
- this is worth deeper verification because it may indicate stale endpoint acceptance or no-op success behavior on a logically invalid state

Current bowl conclusions:
- admin-only bowl actions appear protected
- standard request -> update -> approve workflow looked coherent
- bulk actions succeed even on empty queue
- potential weirdness remains around `updateJoinRequestReason` accepting calls when no pending request is present

### Best next targets
1. verify whether `updateJoinRequestReason` after membership actually mutates any persisted state or is just a no-op `200`
2. recreate a fresh pending request using a truly non-member actor if possible
3. expand preview-leak testing around `/post/{id}/preview`
4. fetch the leaked CloudFront preview asset directly and see whether it is publicly accessible
5. continue deeper `user/update` state-diff testing
6. reverse real request shape for `link/getPreview`
7. improve resource coverage for room/report/join-code scenarios

### Preview leak strengthening
Runs:
- `runs/fishbowl-run-20260420T034732Z.jsonl`
- `runs/fishbowl-run-20260420T034956Z.jsonl`

Confirmed again:
- unauthorized authenticated actor can call `GET /post/{id}/preview` and receive `200`
- response includes stable CloudFront preview URL for restricted post(s)
- corresponding `GET /post/{id}/shareUrl` can still return `401 Post in quarantine`
- direct fetch of leaked CloudFront preview asset returns `200 image/png`

Notable evidence:
- same preview URL was returned on repeated fetches in the replay test
- direct asset fetch returned PNG bytes successfully
- this materially strengthens the reportability of the preview leak as a derived-content exposure issue, not just metadata inconsistency

### Bowl ghost-state update confirmation
Run:
- `runs/fishbowl-run-20260420T034956Z.jsonl`

Confirmed again:
- `POST bowl/{id}/updateJoinRequestReason` returns `200 {success:true}` even when the user already has access and no pending request exists
- repeated ghost writes also return `200`
- admin view of `incomingJoinRequests` remains empty
- related state-sensitive actions behave coherently and reject with `406 User already has an access to this bowl`

Interpretation:
- likely stale/no-op success or workflow-state validation gap on `updateJoinRequestReason`
- not as strong as the preview leak, but a real logic inconsistency worth preserving

### Post-ID acquisition check via search
Run:
- `runs/fishbowl-run-20260420T163603Z.jsonl`

Scenario executed:
- create a unique post as John
- attempt direct access to that post as Ahmed
- search for the unique text via feed-local and global post/comment search

Concrete results:
- John created post `69e655f1865c81e5c7491977`
- unique text used:
  - `search-leak-probe john hidden phrase 7f31c2c9`
- Ahmed direct `GET /post/69e655f1865c81e5c7491977` -> `401 Post in quarantine`
- Ahmed `POST /feed/69e575de1abc9b71e449b9e7/searchWithComments` with that exact text -> `401 User cannot use this crowd`
- Ahmed `GET /search/post?q=<unique text>` -> `200` with `posts: []`
- Ahmed `GET /search/comment?q=<unique text>` -> `200` with `results: []`

Interpretation:
- this specific search-based acquisition path did not recover the inaccessible post ID or content for Ahmed
- global search did not surface the post by its exact unique text
- feed-local search on John's feed was correctly denied
- this weakens a `search/post`-style acquisition chain for this exact case

Still important:
- the preview bug remains valid once a `postId` is known through another realistic path (for example prior legitimate access, retained client state, notifications, or another lower-sensitivity endpoint)
- we still need to test additional ID-acquisition paths rather than assuming search is enough

### New post sidecar inconsistency
Run:
- `runs/fishbowl-run-20260420T171532Z.jsonl`

Target:
- unauthorized Ahmed against John's post `69e587fa24b8ba595fd90e41`

Results:
- `GET /post/{id}` -> `401 Post in quarantine`
- `GET /post/{id}/userData` -> `401 Post in quarantine`
- `GET /post/{id}/highlightedComments` -> `401 Post in quarantine`
- `GET /post/{id}/comments` -> `401 Post in quarantine`
- **`GET /post/{id}/meta` -> `200`**
- **`GET /post/{id}/userSignType` -> `200`**

Leaked data from sidecar endpoints included:
- sign type details
- sign object fields such as:
  - `companyDisplayName`
  - `professionalTitle`
  - `jobTitle`
  - `userColor`
- bookmark/subscription state in `/meta`

Interpretation:
- this is another access-control inconsistency on restricted posts
- full post fetch is denied, but metadata/sign sidecar endpoints still return data
- lower impact than the preview asset leak, but definitely a real authz mismatch and possibly useful as a chained reconnaissance step

### Listing / activity follow-up
Same run also checked broader listing surfaces.

Observed:
- `GET /feed/{johnFeedId}/posts` -> `401 User cannot use this crowd`
- `GET /feed/{johnFeedId}/meta` -> `401 User cannot use this crowd`
- `GET /user/notifications` -> `200 []`
- `GET /activities/bookmarks` -> no useful leak
- `GET /activities/comments?sort=byDate` -> returned comment activity including `postId` references

Important nuance:
- the returned comment-activity data included a `postId`, but at least in this run it referred to Ahmed-owned testing activity, not a newly demonstrated leak of John's hidden post ID
- still worth revisiting because activity-style endpoints clearly expose object linkage fields

Current takeaway:
- we now have a second family of post-side auth inconsistencies besides `/preview`
- the best next steps are to probe more post sidecar/public endpoints and see whether any of them expose enough data to strengthen either a standalone report or the acquisition chain for `/preview`

### Contacts / networking first pass
Run:
- `runs/fishbowl-run-20260420T183720Z.jsonl`

Results:
- `GET /contacts/findCoworkers` as Ahmed -> `200 []`
- `GET /contacts/findSuggestedCoworkers` as Ahmed -> `200` with suggested real user profiles
- `GET /usersWithThingsInCommon` as Ahmed -> `200 []`
- `GET /users/{johnUserId}/mutualContacts` as Ahmed -> `200 []`
- `GET /users/{johnUserId}/mutualFeeds` as Ahmed -> `200 []`
- `GET /users/{ahmedUserId}/mutualContacts` as John -> `200 []`
- `GET /users/{ahmedUserId}/mutualFeeds` as John -> `200 []`

Important networking result:
- Ahmed called `GET /bowl/{johnFeedId}/networkingUsersWithThingsInCommon`
- response -> `200 []`
- this is notable because Ahmed previously receives `401 User cannot use this crowd` on direct feed/post surfaces for John's bowl

Interpretation:
- even though the returned list was empty, the endpoint appears callable cross-bowl without the same access control used on normal bowl content surfaces
- this may be an authorization inconsistency / weaker guard on networking discovery endpoints
- needs strengthening by finding a bowl/user combination where the response is non-empty or where response differences create an existence/privacy oracle

Networking status mutation:
- `POST /bowl/{bowlId}/networkingStatus` with body `{isEnabled:true}` returned `400 Incorrect input data` on both John's and Ahmed's bowls
- likely wrong request shape, so no conclusion yet

Current takeaway for this section:
- no large privacy leak landed in the first contacts pass
- but `networkingUsersWithThingsInCommon` is now a real candidate because it returned `200` on a bowl surface that otherwise denies Ahmed

### Chat/thread retest with corrected API shapes
Run:
- `runs/fishbowl-run-20260420T184702Z.jsonl`

What changed:
- decompiled source confirmed real thread API signatures:
  - `POST /thread` with `ThreadModel`
  - `GET /threads`
  - `GET /thread/{threadId}`
  - `GET /thread/{threadId}/messages`
  - `POST /thread/{threadId}/message`
  - `POST /thread/{threadId}/archive`
  - `POST /thread/{threadId}/restore`
  - `POST /thread/{threadId}/leave`

Results:
- `POST /thread` with minimal body `{feedId, userId, signType}` still returned `400 Incorrect input data`
- `GET /threads` worked:
  - Ahmed -> `200 []`
  - John -> `200` with multiple real thread objects
- extracted real John thread id from thread list:
  - `69e66ee20b04d070599361eb`

Access-control validation on that real thread:
- Ahmed `GET /thread/{id}` -> `401 You dont have an access to this thread`
- Ahmed `GET /thread/{id}/messages` -> `401`
- Ahmed `POST /thread/{id}/message` -> `401`
- Ahmed `POST /thread/{id}/archive` -> `401`
- Ahmed `POST /thread/{id}/restore` -> `401`

Participant behavior on same thread:
- John `GET /thread/{id}` -> `200`
- John `GET /thread/{id}/messages` -> `200`
- messages response included a system starter message with `messageType: 6`

Interpretation:
- once a valid thread id is known, thread read/write/archive/restore access control appears coherent for outsider Ahmed on this tested thread
- previous chat testing failures were partly due to bad IDs / bad creation shape rather than immediate route confusion
- thread creation still needs fuller `ThreadModel` reconstruction if we want to test invite-state, archive/restore lifecycle, or post-leave behavior on threads we control

### Company discovery first pass
Run:
- `runs/fishbowl-run-20260420T190952Z.jsonl`

What worked:
- `GET /companies/searchAutocomplete?q=Tesla&subtype=0` -> `200` with company-name suggestions
- `GET /companies/searchAutocomplete?q=Deliver&subtype=0` -> `200` with company-name suggestions
- `GET /education/school/search?q=Tesla` -> `200` with school suggestions including unverified variants
- `POST /company/peopleYouMayKnowSSO` baseline body -> `200 {users:[], totalCount:0}`

What did not work yet:
- `POST /company/peopleYouMayKnow` baseline body -> `400 Incorrect input data`

Interpretation:
- company discovery routes are reachable and return real autocomplete data
- current probe did not yet extract a concrete numeric/object company id, so the deeper `/companies/{companyId}/...` followState/profile/pymk/search/post checks did not run in this batch
- `peopleYouMayKnow` still needs exact request shape reconstruction
- no company bug landed yet from this first pass

### Report / moderation first pass
Run:
- `runs/fishbowl-run-20260420T191324Z.jsonl`

What was tested:
- tried several plausible report body shapes against:
  - `POST /post/{postId}/report`
  - `POST /comment/{commentId}/report`
- goal was to obtain a report id, then test `GET /report/{reportId}` cross-user

Results:
- reporting John's restricted post as Ahmed:
  - bodies containing `issueType` + `payloadText` -> `401 Post in quarantine`
  - bodies missing the expected shape -> `400 Incorrect input data`
- reporting John's comment target as Ahmed:
  - plausible report bodies -> `401 User cannot use this crowd`
  - malformed bodies -> `400 Incorrect input data`
- no `reportId` was obtained, so `GET /report/{reportId}` was not exercised in this batch

Interpretation:
- report submission routes do appear protected by the same underlying visibility/access guard on these tested objects
- this batch did not surface a moderation leak or report retrieval issue
- to continue in this section, we would need either:
  - a target object Ahmed can validly report, or
  - the exact report body shape plus a flow that returns a report id



## 2026-04-21 bowl deep phase run

### Bowl phase 1 — invite primitive discovery

- admin inviteCode Ahmed bowl -> 401 Invalid auth key
- admin inviteLink Ahmed bowl -> 401 Invalid auth key
- outsider inviteCode Ahmed bowl -> 200
- outsider inviteLink Ahmed bowl -> 400 You've reached your limit of bowls to join. Leave 1 bowl to join another. Bowls are listed by the last time you visited each.
- admin inviteCode John bowl -> 200
- admin inviteLink John bowl -> 400 You've reached your limit of bowls to join. Leave 1 bowl to join another. Bowls are listed by the last time you visited each.
- outsider inviteCode John bowl -> 401 Invalid auth key
- outsider inviteLink John bowl -> 401 Invalid auth key

### Bowl phase 2 — join-code metadata / validity probing

- getBowlByJoinCode valid code raw -> 200
- getBowlByJoinCode invalid code raw -> 400 Bowl link data is invalid
- getBowlByJoinCode valid code alt body -> 400 Incorrect input data
- getBowlByJoinCode invalid code alt body -> 400 Incorrect input data

### Bowl phase 3 — request-only bypass attempts via code/link/direct paths

- admin changeJoinMode Ahmed bowl -> request-only -> 401 Invalid auth key
- admin set request settings Ahmed bowl -> 401 Invalid auth key
- outsider direct join Ahmed bowl -> 406 User already has an access to this bowl
- outsider joinByCode raw code -> 400 You've reached your limit of bowls to join. Leave 1 bowl to join another. Bowls are listed by the last time you visited each.
- outsider joinByCode alt joinCode -> 400 Incorrect input data
- outsider requestJoin baseline Ahmed bowl -> 406 User already has an access to this bowl
- admin incomingJoinRequests Ahmed bowl -> 401 Invalid auth key

### Bowl phase 4 — requestJoin validation asymmetry

- requestJoin JSON {} -> 406 User already has an access to this bowl
- requestJoin JSON {'joinReason': ''} -> 406 User already has an access to this bowl
- requestJoin JSON {'joinReason': '   '} -> 406 User already has an access to this bowl
- requestJoin JSON {oversized} -> 406 User already has an access to this bowl
- requestJoin JSON {'joinReason': 'valid reason from phase4'} -> 406 User already has an access to this bowl
- admin incomingJoinRequests after phase4 -> 401 Invalid auth key

### Bowl phase 5 — ghost-state follow-up

- updateJoinRequestReason ghost write #1 -> 200 success=True
- updateJoinRequestReason ghost write #2 -> 200 success=True
- admin incomingJoinRequests after ghost writes -> 401 Invalid auth key
- member cancelJoinRequest after ghost writes -> 406 User already has an access to this bowl
- member requestJoin after ghost writes -> 406 User already has an access to this bowl
- member join after ghost writes -> 406 User already has an access to this bowl
- admin dismissJoinRequest for John after ghost writes -> 401 Invalid auth key
- admin approveJoinRequest for John after ghost writes -> 401 Invalid auth key

### Bowl phase conclusions

- Phase 1 recovered invite artifacts: codes=2 links=0
- code artifact: outsider inviteCode Ahmed bowl :: code=yxzcs
- code artifact: admin inviteCode John bowl :: code=1yhuq

## 2026-04-21 bowl verification follow-up

### Session/auth sanity checks

- Ahmed on Ahmed bowl incomingJoinRequests -> 401 Invalid auth key
- John on Ahmed bowl incomingJoinRequests -> 403 You dont have a permission to do this action
- Ahmed on John bowl incomingJoinRequests -> 401 Invalid auth key
- John on John bowl incomingJoinRequests -> 200 list_len=0

### Invite-code and join-code verification

- John getBowlByJoinCode yxzcs -> 200 {'_id': '69e57540d2388363f6553018', 'name': 'Testing Ahmed', 'isLocked': False, 'priority': 0, 'background': {'from': 'A46600', 'to': 'D16500'}, 'fishIconColor': '6b0b0b', 'type': 2, 'bowlType': None,
- John getBowlByJoinCode 1yhuq -> 200 {'_id': '69e575de1abc9b71e449b9e7', 'name': 'Testing John', 'isLocked': False, 'priority': 0, 'background': {'from': 'FFA069', 'to': 'F95267'}, 'fishIconColor': '9d2222', 'type': 2, 'bowlType': None,
- Ahmed inviteCode own bowl -> 401 Invalid auth key
- John inviteCode Ahmed bowl -> 200 {'code': 'yxzcs'}
- Ahmed inviteCode John bowl -> 401 Invalid auth key
- John inviteCode own bowl -> 200 {'code': '1yhuq'}

### Verification conclusions

- confirmed owner/admin can retrieve invite code on at least one bowl: John inviteCode own bowl
- getBowlByJoinCode accepts raw `code` and returns bowl metadata for yxzcs (top-level keys: _id,allowedMembershipType,background,bowlType,bowlTypeName,bowlTypes,categories,checklistBowl,companyMentionsEnabled,creationDate,divisions,feedState)
- getBowlByJoinCode accepts raw `code` and returns bowl metadata for 1yhuq (top-level keys: _id,allowedMembershipType,background,bowlType,bowlTypeName,bowlTypes,categories,checklistBowl,companyMentionsEnabled,creationDate,divisions,feedState)

## 2026-04-21 bowl continued testing

### Phase 4 — unauthorized admin/settings actions (clean pass)

- John incomingJoinRequests on Ahmed bowl -> 403 You dont have a permission to do this action
- John approveJoinRequest on Ahmed bowl for self -> 403 You dont have a permission to do this action
- John dismissJoinRequest on Ahmed bowl for self -> 403 You dont have a permission to do this action
- John approveAllJoinRequests on Ahmed bowl -> 403 You dont have a permission to do this action
- John dismissAllJoinRequests on Ahmed bowl -> 403 You dont have a permission to do this action
- John changeJoinMode on Ahmed bowl -> 403 You dont have a permission to do this action
- John changeRequestToJoinSettings on Ahmed bowl -> 403 You dont have a permission to do this action

### Phase 5 — cross-object / cross-bowl mismatch probes

- John blockUserByComment on Ahmed bowl using John-post + Ahmed-comment -> 400 Incorrect input data
- John blockUserByPost on Ahmed bowl using John post -> 400 Incorrect input data

### Phase 6 — join-code metadata leak characterization

- John getBowlByJoinCode yxzcs -> 200 {'_id': '69e57540d2388363f6553018', 'name': 'Testing Ahmed', 'isLocked': False, 'priority': 0, 'background': {'from': 'A46600', 'to': 'D16500'}, 'fishIconColor': '6b0b0b'} name=Testing Ahmed id=69e57540d2388363f6553018 type=2 joinMode=1 publicFeed=None
- John getBowlByJoinCode 1yhuq -> 200 {'_id': '69e575de1abc9b71e449b9e7', 'name': 'Testing John', 'isLocked': False, 'priority': 0, 'background': {'from': 'FFA069', 'to': 'F95267'}, 'fishIconColor': '9d2222'} name=Testing John id=69e575de1abc9b71e449b9e7 type=2 joinMode=1 publicFeed=None
- John getBowlByJoinCode zzzzz -> 400 Bowl link data is invalid

### Phase 7 — post-membership stale-state retry matrix

- John updateJoinRequestReason stale write A -> 200 success=True
- John updateJoinRequestReason stale write B -> 200 success=True
- John requestJoin after stale writes -> 406 User already has an access to this bowl
- John cancelJoinRequest after stale writes -> 406 User already has an access to this bowl
- John join after stale writes -> 406 User already has an access to this bowl

### Continued-test conclusions

- John cleanly receives 403 on Ahmed-bowl admin/moderation/settings routes, strengthening that those actions are authz-protected when the session is valid.
- `getBowlByJoinCode` remains a real metadata exposure surface: a short invite code is enough to recover bowl identity and properties.
- `updateJoinRequestReason` still behaves inconsistently: it returns 200 success for John on Ahmed's bowl while `join`, `requestJoin`, and `cancelJoinRequest` all say John already has access.
- Cross-bowl moderation mismatch probes did not bypass here; they should be treated as negative evidence for now, not a finding.

## 2026-04-21 broad non-post surface pass

### User/profile surface

- Ahmed availableDivisions -> 401 Invalid auth key
- Ahmed bowlsPushState -> 401 Invalid auth key
- Ahmed currentFeeds -> 401 Invalid auth key
- Ahmed currentBowls removeSuggestions -> 401 Invalid auth key
- Ahmed confirmTermsOfUse -> 401 Invalid auth key
- Ahmed confirmTermsOfUseForLegacyUser -> 200 success=True
- Ahmed checklist markAsSeen baseline -> 401 Invalid auth key
- Ahmed changeTitle baseline -> 401 Invalid auth key
- Ahmed addressBookUpdate minimal -> 401 Invalid auth key
- Ahmed addressBookUpdate malformed -> 401 Invalid auth key

### Discovery / contacts / networking surface

- Ahmed findCoworkers -> 401 Invalid auth key
- Ahmed findSuggestedCoworkers -> 401 Invalid auth key
- Ahmed usersWithThingsInCommon -> 401 Invalid auth key
- Ahmed searchCompany Tesla -> 401 Invalid auth key
- Ahmed companies autocomplete Tesla -> 200 list_len=12
- Ahmed education school search Cairo -> 401 Invalid auth key
- Ahmed networkingUsersWithThingsInCommon on John bowl -> 401 Invalid auth key
- John networkingUsersWithThingsInCommon on Ahmed bowl -> 200 list_len=0

### Address-book shape variants

- Ahmed user/addressBook {'emails': ['mrjohnham2000@gmail.com', 'nobody@example.invalid']} -> 401 Invalid auth key
- Ahmed user/addressBook {'contacts': [{'email': 'mrjohnham2000@gmail.com'}, {'email': 'nobody@example.invalid'}]} -> 401 Invalid auth key
- Ahmed user/addressBook {'countryCode': 'EG', 'contacts': [{'phoneNumber': '01000000000'}]} -> 401 Invalid auth key
- Ahmed user/addressBook {'countryCode': 'EG', 'updates': [{'email': 'mrjohnham2000@gmail.com', 'deleted': False}]} -> 401 Invalid auth key
- Ahmed contacts/findUsersInAddressBook follow-up -> 401 Invalid auth key

### link/getPreview shape probes

- Ahmed link/getPreview {'url': 'https://example.com'} -> 401 Invalid auth key
- Ahmed link/getPreview {'link': 'https://example.com'} -> 401 Invalid auth key
- Ahmed link/getPreview {'targetUrl': 'https://example.com'} -> 401 Invalid auth key
- Ahmed link/getPreview {'url': 'https://example.com', 'feedId': ''} -> 401 Invalid auth key
- Ahmed link/getPreview {'url': 'https://example.com', 'source': 'post'} -> 401 Invalid auth key

### Broad-pass takeaways

- This pass is meant to widen coverage away from posts and bowls and identify non-post surfaces with either weak validation, surprising data exposure, or request-shape footholds.

## 2026-04-21 john-led broad continuation

### John-valid session probes

- John availableDivisions -> 200 list_len=11
- John bowlsPushState -> 200 list_len=43
- John currentFeeds -> 200 list_len=46
- John currentBowls removeSuggestions -> 200 list_len=40
- John confirmTermsOfUse -> 200 success=True
- John confirmTermsOfUseForLegacyUser -> 200 success=True
- John checklist markAsSeen -> 400 Incorrect input data
- John changeTitle -> 200 {state}
- John companies autocomplete Tesla -> 200 list_len=12
- John education school search Cairo -> 200 list_len=3
- Anon companies autocomplete Tesla -> 200 list_len=12
- Anon education school search Cairo -> 401 Invalid auth key

### link/getPreview with John session

- John link/getPreview {'url': 'https://example.com'} -> 200 {description,domain,imageSize,metaType,title}
- John link/getPreview {'link': 'https://example.com'} -> 500 Cannot read properties of undefined (reading 'match')
- John link/getPreview {'targetUrl': 'https://example.com'} -> 500 Cannot read properties of undefined (reading 'match')
- John link/getPreview {'url': 'https://www.wikipedia.org'} -> 200 {description,domain,imageUrl,metaType,title}

### Address-book and discovery with John session

- John user/addressBook {'emails': ['mrjohnham2000@gmail.com', 'nobody@example.invalid']} -> 200 success=True
- John user/addressBook {'contacts': [{'email': 'mrjohnham2000@gmail.com'}, {'email': 'nobody@example.invalid'}]} -> 200 success=True
- John user/addressBook {'countryCode': 'EG', 'contacts': [{'phoneNumber': '01000000000'}]} -> 200 success=True
- John contacts/findUsersInAddressBook -> 200 list_len=0

### Misc discovery/networking with John session

- John findCoworkers -> 200 list_len=0
- John findSuggestedCoworkers -> 200 list_len=20
- John usersWithThingsInCommon -> 200 list_len=0
- John mentions/searchCompany Tesla -> 200 list_len=5
