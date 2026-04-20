# Bowl Test Plan

Goal: exhaustively test the realistic bowl-related authz, workflow, and logic scenarios that are reachable with the current Fishbowl identities and seeded bowls.

Known live capabilities:
- Ahmed is admin of Ahmed's bowl
- John is admin of John's bowl
- We can mutate join mode on both bowls
- We can configure request-to-join settings on both bowls
- We can create real pending join requests (confirmed: John -> Ahmed bowl)
- We can read incoming join requests as the bowl admin

Known limits right now:
- no confirmed bowl creation endpoint yet
- no confirmed join code or join-link generation route yet
- only two seeded identities, so multi-requester and multi-admin concurrency is limited

---

## Phase 1 — Admin capability and baseline verification

### Scenario group A: admin capability mapping
- verify which actor can call:
  - `GET bowl/{id}/incomingJoinRequests`
  - `POST bowl/{id}/changeJoinMode`
  - `POST bowl/{bowlId}/changeRequestToJoinSettings`
- expected:
  - owner admin gets `200`
  - non-admin gets `403`

Purpose:
- identify which bowls can be used as real workflow targets

---

## Phase 2 — Join mode and request settings behavior

### Scenario group B: direct join vs requestJoin behavior by mode
For each admin-owned bowl:
1. set `joinMode = regular/open`
2. test from non-member:
   - `POST bowl/{bowlId}/join`
   - `POST bowl/{id}/requestJoin`
   - `POST bowl/{id}/cancelJoinRequest`
3. set `joinMode = request-only`
4. repeat the same sequence

Things to look for:
- direct join still working in request-only mode
- requestJoin still accepted in regular mode
- stale cancel behavior when no request exists
- contradictory state transitions

### Scenario group C: request-settings enforcement
Set request-only mode and configure:
- `isJoinReasonRequired = true`
- `isMultipleChoiceEnabled = false`
- `shouldRequestPhoto = false`

Then test:
- missing `joinReason`
- blank `joinReason`
- oversized `joinReason`
- valid `joinReason`
- `updateJoinRequestReason` with invalid/valid values

If feasible later:
- test multipart `requestJoin` variant vs JSON variant

Purpose:
- validation asymmetry
- workflow abuse after initial request creation

---

## Phase 3 — Pending request lifecycle

### Scenario group D: request -> update -> approve
1. create pending request
2. update join reason
3. verify update appears in admin `incomingJoinRequests`
4. approve request
5. confirm pending queue clears
6. test follow-up calls from requester:
   - `requestJoin`
   - `join`
   - `cancelJoinRequest`

Purpose:
- state consistency after approval

### Scenario group E: request -> update -> dismiss
1. create pending request
2. update join reason
3. dismiss request
4. confirm pending queue clears
5. requester retries:
   - `requestJoin`
   - `updateJoinRequestReason`
   - `cancelJoinRequest`
   - `join`

Purpose:
- dismissal handling
- stale request editing/cancel edge cases

### Scenario group F: request -> approveAll / dismissAll
1. create at least one pending request
2. call `approveAllJoinRequests`
3. separately repeat with `dismissAllJoinRequests`
4. verify queue state and requester behavior afterward

Purpose:
- bulk action correctness
- stale-state side effects

---

## Phase 4 — Unauthorized admin actions

### Scenario group G: unauthorized request moderation
As non-admin actor against foreign bowl:
- `approveJoinRequest`
- `dismissJoinRequest`
- `approveAllJoinRequests`
- `dismissAllJoinRequests`
- `incomingJoinRequests`

Purpose:
- admin-only authz validation

### Scenario group H: unauthorized bowl settings mutations
As non-admin actor against foreign bowl:
- `changeJoinMode`
- `changeRequestToJoinSettings`

Purpose:
- privilege escalation checks

---

## Phase 5 — Cross-object / IDOR-style mismatches

### Scenario group I: cross-bowl moderation object mismatch
Use bowl A with comment/post from bowl B on:
- `blockUserByComment`
- `blockUserByPost`

Test as:
- non-admin
- admin of bowl A if possible

Purpose:
- object/bowl binding checks
- potential cross-bowl moderation IDOR

### Scenario group J: foreign user approval/dismiss
With live or synthetic request state:
- try `approveJoinRequest` / `dismissJoinRequest` using:
  - user who requested the bowl
  - user who did not request the bowl
  - user from another bowl context

Purpose:
- user/bowl binding checks

---

## Phase 6 — Join code / invite link routes

### Scenario group K: join code discovery and join by code
If we can obtain a code:
- `POST bowl/getBowlByJoinCode`
- `POST bowl/joinByCode`

Test in:
- regular bowl mode
- request-only bowl mode

Purpose:
- bypass of request-only policy
- metadata leak by code lookup

### Scenario group L: join by link
If we can obtain or infer link body shape:
- `POST bowl/{bowlId}/joinToBowlByLink`

Purpose:
- bypass of request-only policy

---

## Phase 7 — State desync and race-style sequences

### Scenario group M: request while settings change
1. requester submits request
2. admin changes join mode/settings
3. requester retries `join` / `requestJoin` / `updateJoinRequestReason`
4. admin approves/dismisses afterward

Purpose:
- stale validation / workflow desync

### Scenario group N: post-approval and post-dismiss retry matrix
After approval or dismissal, try:
- `requestJoin`
- `join`
- `cancelJoinRequest`
- `updateJoinRequestReason`

Purpose:
- stale-state endpoint handling

---

## Execution order

1. admin capability verification
2. request-only setup on Ahmed bowl
3. request/update/approve path
4. request/update/dismiss path
5. approveAll/dismissAll path
6. unauthorized admin actions
7. settings mutation authz
8. cross-bowl mismatch tests
9. code/link tests if we can source code/link
10. desync sequences

---

## Evidence to record after every test

For each scenario:
- actor
- bowl id
- join mode before/after if changed
- settings before/after if changed
- request body
- status code
- response body
- `incomingJoinRequests` snapshot when relevant
- requester follow-up behavior after approve/dismiss
- notes about consistency vs inconsistency

---

## Immediate executable next steps

The current environment already supports these right now:
- request/update/approve
- request/update/dismiss
- approveAll/dismissAll
- unauthorized approval/dismiss/bulk actions
- unauthorized settings mutations
- cross-bowl block mismatch tests
- post-approval/post-dismiss retry matrix

That is the operational starting set to execute now.
