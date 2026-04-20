# Fishbowl Endpoints Summary

Source analyzed: `/home/ahmex/Downloads/main.20ae4b101bd2326b5385.js`

Notes:
- Base API observed elsewhere in bundle: `https://api.fishbowlapp.com/v4`
- This file is a static bundle-derived recon summary.
- Fields marked as inferred are based on client-side call sites and may not be exhaustive.
- Format: `function | method | endpoint | query params | request body | notes`

---

## Threads / Direct Messages

| function | method | endpoint | query params | request body | notes |
|---|---|---|---|---|---|
| `getThreadMetadata(threadId)` | GET | `/thread/{threadId}` | none | none | Fetch thread metadata |
| `getThreadMessages(threadId, startTimestamp)` | GET | `/thread/{threadId}/messages` | `startTimestamp` optional | none | Constructed as `/thread/${id}/messages?startTimestamp=${ts}` when provided |
| `createMessage(threadId, payload)` | POST | `/thread/{threadId}/message` | none | raw caller payload | Exact schema not fully recovered; analytics reads `payload.type` |
| `getUserThreads()` | GET | `/threads` | none | none | User inbox / thread list |
| `cancelThread(threadId)` | POST | `/thread/{threadId}/cancel` | none | `{}` | Used for pending thread cancellation |
| `startThread(payload)` | POST | `/thread` | none | shallow copy of caller payload | API wrapper: `this.http.post("/thread", {...G})` |
| `acceptThread(threadId)` | POST | `/thread/{threadId}/accept` | none | `{}` | Accept invite |
| `rejectThread(threadId)` | POST | `/thread/{threadId}/reject` | none | `{}` | Reject invite |
| `wave(userId, feedId?)` | POST | `/thread/wave` | none | `{ userId, feedId? }` | Lightweight initiation / wave flow |
| `leaveThread(threadId)` | POST | `/thread/{threadId}/leave` | none | `{}` | Leave thread |
| `blockUser(threadId, internalUserId, reason)` | POST | `/thread/{threadId}/blockUser` | none | `{ internalUserId, reason }` | UI appears to cap `reason` at 2000 chars |
| `prefetchUserData(id, isComment=false)` | GET | `/{post|comment}/{id}/userData` | none | none | Thread-adjacent user-data prefetch |

### Recovered `POST /thread` body shapes

**Post/comment-origin start flow:**

```json
{
  "signType": "<selectedSignType or FIRST_LAST_NAME>",
  "sourceContentType": "<sourceContentType>",
  "feedId": "<optional>",
  "sourceContentId": "<optional>"
}
```

**Direct user-start flow:**

```json
{
  "sourceContentType": "NETWORKING",
  "userId": "<targetUserId>",
  "signType": "FIRST_LAST_NAME"
}
```

**Best combined inferred schema:**

```json
{
  "signType": "<required or effectively required>",
  "sourceContentType": "<required>",
  "userId": "<optional in direct-user initiation>",
  "feedId": "<optional>",
  "sourceContentId": "<optional>"
}
```

---

## Posts / Threads / Feed Content

| function | method | endpoint | query params | request body | notes |
|---|---|---|---|---|---|
| `getPostData(postId)` | GET | `/post/{postId}` | none | none | Post detail |
| `getPublicPostData(postId)` | GET | `/public/posts/{postId}` | none | none | Public post detail |
| `getPostMeta(postId)` | GET | `/post/{postId}/meta` | none | none | Post metadata |
| `checkPostSignType(postId)` | GET | `/post/{postId}/userSignType` | none | none | Current user sign-type check |
| `getSubscriptions(postId)` | GET | `/post/{postId}/subscriptions` | none | none | Subscription state |
| `getPostRelatedData(postId)` | GET | `/public/posts/{postId}/relatedData` | `relatedDataType=1` | none | Related data / posts |
| `getFeedPosts(feedId, page, category?, showFeaturedPost?, accessCode?)` | GET | auth: `/feed/{feedId}/posts` ; public: `/public/feeds/{feedId}/posts` | auth: `sort=byDate`, `skipSystemMessages=true`, `start=20*(page-1)`, `count=20`, optional `category`, optional `showFeaturedPost=true` ; public: `page`, optional `accessCode` | none | Exact route recovered from broader extraction |
| `getConsolidatedFeed()` | GET | `/feed/consolidated/posts` | none seen | none | Consolidated feed |
| `getConsolidatedMeta()` | GET | `/feed/consolidated/meta` | none seen | none | Consolidated feed metadata |
| `getRecommendedPosts()` | GET | `/feed/consolidated/recommendedPosts` | none seen | none | Recommended posts |
| `getThreads(search, paginationKey?)` | POST | `/search/crowdContent` | none | `{ search, paginationKey? }` | Thread/content search |
| `searchBowlThreads(feedId, page=0, search="")` | POST | `/feed/{feedId}/searchWithComments` | none | `{ start: 20*page, count: 20, search }` | Search within feed/bowl |
| `searchCompanyThreads(companyId, page, term)` | GET | `/companies/{companyId}/search` | `start=20*page`, `count=20`, `search=<term>` | none | Company thread search |
| `createPost(payload)` | POST | `/post` | none | payload | Exact schema only partially recovered from UI hints |
| `likePost(postId, body)` | POST | `/post/{postId}/like` | none | `{ signType, reactionType }` | `reactionType` defaults to `0` client-side |
| `dislikePost(postId)` | POST | `/post/{postId}/dislike` | none | none / likely `{}` | Client calls endpoint directly |
| `addToBookmark(postId)` | POST | `/post/{postId}/addToBookmarks` | none | none / likely `{}` | Save post |
| `removeFromBookmark(postId)` | POST | `/post/{postId}/removeFromBookmarks` | none | none / likely `{}` | Remove save |
| `reportContent(postId, ..., isComment=false)` | POST | `/post/{postId}/report` | none | report payload | Comment variant below |
| `trackShare(postId, shareSourceId, shareSourceType, signType)` | POST | `/post/{postId}/trackShare` | none | `{ signType, shareSourceType, shareSourceId }` | Share analytics |
| `getPostInviteLink(postId)` | GET | `/post/{id}/shareURL` | unknown optional share params from caller | none | Post share link |
| `hasNewPosts(feedId, body)` | POST | `/feed/{feedId}/hasNewPosts` | none | `{ lastPostDate, skipSystemMessages: 1 }` | New posts badge / polling |
| `getMyPosts(page, count=20)` | GET | unknown exact path in retained summary | pagination inferred | none | Summary says “my posts” exists |
| `getLikedPosts(...)` | GET | unknown exact path in retained summary | unknown | none | Function identified |
| `getMySavedPosts(page, count=20)` | GET | unknown exact path in retained summary | pagination inferred | none | Function identified |

### Recovered / inferred `createPost` UI hints

```json
{
  "commentType": "<type>",
  "messageData": {
    "text": "<text>",
    "url": null
  },
  "messageType": "TEXT or PHOTO",
  "signType": "<selected sign type>",
  "uploadedFile": "<file if present>",
  "img": "<img if present>"
}
```

---

## Comments / Replies

| function | method | endpoint | query params | request body | notes |
|---|---|---|---|---|---|
| `getPostComments(postId, timestamp, direction="asc", count=20, companyPost=false)` | GET | `/post/{postId}/comments` | `count`, `direction`, optional `timestamp`, optional `companyPost=true` | none | Main authenticated comments fetch |
| `getPublicPostComments(postId, page)` | GET | `/public/posts/{postId}/comments` | `page`, `sort=likes` | none | Public comments view |
| `getComment(commentId)` | GET | `/comment/{commentId}` | none | none | Single comment fetch |
| `getReplies(commentId, count, direction, timestamp)` | GET | `/comment/{commentId}/replies` | `count`, `direction`, `timestamp` | none | Replies listing |
| `getCommentReplies(commentId, count=20, direction="desc", timestamp?)` | GET | `/comment/{commentId}/replies` | `count`, `direction`, `timestamp` | none | Wrapper around `getReplies` |
| `getHighlightedComments(postId, highlightType?)` | GET | `/post/{postId}/highlightedComments` | `higlightType=<value>` optional | none | Note spelling in bundle appears `higlightType` |
| `getPublicHighlightedComments(postId)` | GET | `/public/posts/{postId}/highlightedComments` | none seen | none | Public highlighted comments |
| `createComment(payload)` | POST | `/comment` | none | payload | Generic comment create |
| `createFeedComment(payload)` | POST | `/comment` | none | payload including `contentId` | Feed-specific creation flow |
| `createCommentForFeedComments(payload)` | POST | `/comment` | none | payload including `contentId` | Feed comments flow |
| `createReplyComment(payload)` | POST | `/comment` | none | payload including `contentId` | Reply creation flow |
| `likeComment(commentId, body)` | POST | `/comment/{commentId}/like` | none | `{ signType, reactionType }` | `reactionType` defaults to `0` client-side |
| `dislikeComment(commentId)` | POST | `/comment/{commentId}/dislike` | none | none / likely `{}` | Unlike / dislike |
| `reportContent(commentId, ..., isComment=true)` | POST | `/comment/{commentId}/report` | none | report payload | Comment report path |
| `getCommentInviteLink(commentId)` | GET | `/comment/{id}/shareURL` | unknown | none | Comment share URL |
| `getMyComments(page, count=20)` | GET | unknown exact path in retained summary | pagination inferred | none | Returns `{ results, countOfResults }` |

### Recovered / inferred `createComment` UI hints

```json
{
  "commentType": "<type>",
  "messageData": {
    "text": "<text>",
    "url": null
  },
  "messageType": "TEXT or PHOTO",
  "signType": "<selected sign type>",
  "uploadedFile": "<file if present>",
  "img": "<img if present>",
  "contentId": "<added in feed/reply creation flows>"
}
```

---

## Bowls / Feeds / News / Search

| function | method | endpoint | query params | request body | notes |
|---|---|---|---|---|---|
| `getBowlMetadata(feedId, isAuthorized, ...)` | GET | auth: `/feed/{feedId}` ; public: `/public/feeds/{feedId}` | params object `a={v:2,...}` observed but exact full key set not recovered in snippet | none | Bowl/feed metadata |
| `getBowlPosts(feedId, page, category?, showFeaturedPost?, accessCode?, isAuthorized)` | GET | auth: `/feed/{feedId}/posts` ; public: `/public/feeds/{feedId}/posts` | auth: `sort=byDate`, `skipSystemMessages=true`, `start=20*(page-1)`, `count=20`, optional `category`, optional `showFeaturedPost=true` ; public: `page`, optional `accessCode` | none | Feed/bowl posts listing |
| `getBowlCompanies(feedId, isAuthorized, accessCode?)` | GET | auth: `/bowl/{feedId}/usersCompanyProfiles` ; public: `/public/feeds/{feedId}/companies` | public optional `accessCode` | none | Companies visible in bowl |
| `getBowlSchools(feedId)` | GET | `/bowl/{feedId}/schoolsInBowl` | none | none | Bowl schools |
| `getBowlsToExplore(feedId, isAuthorized, accessCode?)` | GET | auth: `/bowl/suggested` ; public: `/public/feeds/{feedId}/exploreBowls` | auth: `extended=false`, `includeRelatedCategories=true` ; public: `includeRelatedCategories=true`, optional `accessCode` | none | Explore / suggested bowls |
| `getSuggestedBowlsToJoin(followMode)` | GET | `/bowl/suggested` | `extended=true`, `mode=<follow|join>` | none | Suggested bowls to follow/join |
| `getBowlList(params)` | GET | `/bowl/list` | params object | none | Bowl listing |
| `getCrowd(crowdId)` | GET | `/crowd/{crowdId}` | none | none | Crowd lookup |
| `getBowlRecentPost(feedId)` | GET | `/public/feeds/{feedId}/samplePost` | none | none | Sample post |
| `getRecommendedPosts(feedId)` | GET | `/feed/{feedId}/recommendedPosts` | none | none | Feed-specific recommended posts |
| `searchBowlThreads(feedId, page=0, search="")` | POST | `/feed/{feedId}/searchWithComments` | none | `{ start:20*page, count:20, search }` | Search threads/comments inside bowl/feed |
| `getBowlNetworkingUsers(feedId, page)` | GET | `/public/feeds/{feedId}/networkingUsers` | `page=page+1` | none | Returns profiles + totalPages |
| `getBowlNetworkingAvatars(feedId)` | GET | `/bowl/{feedId}/networkingUsersImagesExample` | none | none | Networking avatar sample |
| `getFeedMeta(feedId)` | GET | `/feed/{feedId}/meta` | none | none | Feed metadata |
| `getBowlPinnedPosts(feedId)` | GET | auth: `/feed/{feedId}/pinnedPosts` ; public: `/public/feeds/{feedId}/pinnedPosts` | none | none | Pinned posts |
| `getBowlAllPinnedPosts(feedId, start, count)` | GET | `/feed/{feedId}/pinnedPostsList` | `start`, `count` | none | Full pinned posts list |
| `toggleNetworkingForBowl(feedId, enabled)` | POST | `/bowl/{feedId}/networkingStatus` | none | `{ enabled }` | Toggle networking visibility/state |
| `getBowlNetworkingList(feedId, type, startPage, count=6)` | GET | `/bowl/{feedId}/networkingUsersWithThingsInCommon` | `type`, `start=startPage*count`, `count` | none | Networking users with commonalities |
| `getBowlNetworkingUsers(feedId, page, count=6)` | GET | `/bowl/{feedId}/networkingUsers` | `start=page*count`, `count` | none | Private networking users list |
| `updateJoinRequestReason(feedId, joinReason)` | POST | `/bowl/{feedId}/updateJoinRequestReason` | none | `{ joinReason }` | Update reason for join request |
| `changeJoinRequestSettings(feedId, body)` | POST | `/bowl/{feedId}/changeRequestToJoinSettings` | none | settings payload | Request-to-join settings |
| `cancelJoinRequest(feedId)` | POST | `/bowl/{feedId}/cancelJoinRequest` | none | `{}` | Cancel bowl join request |
| `joinBowlByLink(feedId, code)` | POST | `/bowl/{feedId}/joinToBowlByLink` | none | `{ code }` | Join via shared link |
| `validateMultipleChoiceAnswer(feedId, answer?)` | POST | `/bowl/{feedId}/checkMultipleChoiceAnswer` | none | `{ answer? }` | Validate bowl question answer |
| `requestBowlJoin(feedId, body)` | POST | `/bowl/{feedId}/requestJoin` | none | request payload | Request to join bowl |
| `changeBowlJoinMode(feedId, body)` | POST | `/bowl/{feedId}/changeJoinMode` | none | mode payload | Exact endpoint suffix recovered from truncated extraction context |
| `hasNewPosts(feedId, body)` | POST | `/feed/{feedId}/hasNewPosts` | none | `{ lastPostDate, skipSystemMessages:1 }` | Feed freshness check |
| `getConsolidatedFeed()` | GET | `/feed/consolidated/posts` | none | none | Cross-feed content |
| `getConsolidatedMeta()` | GET | `/feed/consolidated/meta` | none | none | Consolidated metadata |
| `getRecommendedPosts()` | GET | `/feed/consolidated/recommendedPosts` | none | none | Recommended content |

---

## Search / Discovery

| function | method | endpoint | query params | request body | notes |
|---|---|---|---|---|---|
| `getThreads(search, paginationKey?)` | POST | `/search/crowdContent` | none | `{ search, paginationKey? }` | Thread/content search |
| `getBowls(query, page)` | GET | query present: `/bowl/search` ; otherwise `/bowl/list` | search mode: `includeCurrentBowls=true`, `query=<q>`, `mode=<follow|join>` ; list mode: `count=20`, `skip=20*page`, `mode=<follow|join>` | none | Bowl search / listing from search service |
| `getPeople(query="")` | GET | `/user/search` | `includeSelf=true`, optional `q` | none | People search |
| `getBowlNews(query, feedId)` | GET | `/feed/{feedId}/news/search` | `q=<query>` | none | Bowl news search |
| `getBowlComments(search, feedId, paginationKey?)` | POST | `/feed/{feedId}/searchWithComments` | none | `{ search, paginationKey? }` | Search bowl comments/threads |
| `getCompanies(search, page)` | GET | `/companies/` | optional `search`, `count=20`, `start=20*page` | none | Company search/listing |
| `getMentionCompanies(query)` | GET | `/mentions/searchCompany/` | optional `q=<query>` | none | Mention autocomplete |

---

## Companies

| function | method | endpoint | query params | request body | notes |
|---|---|---|---|---|---|
| `searchCompanyThreads(companyId, page, term)` | GET | `/companies/{companyId}/search` | `start=20*page`, `count=20`, `search=<term>` | none | Company thread search |
| `getCompanyPosts(companyId, page, isAuthorized)` | GET | auth: `/companies/{companyId}/posts` ; public: `/public/companies/{companyId}/posts` | auth: `count=20`, `start=20*page` ; public: `page` | none | Company posts listing |
| `getCompanyMetadata(companyId, isAuthorized)` | GET | auth: `/companies/{companyId}/profile` ; public: `/public/companies/{companyId}` | none | none | Company profile / metadata |
| `getCompanyRelatedData(companyId)` | GET | `/public/company/{companyId}/relatedData` | `relatedDataType=1` | none | Company related data |
| `getCompanyCategoryData(companyId, category, page)` | GET | `/public/company/{companyId}/{category}` | `page` | none | Public company category view |
| `getCompanyCategoryDataPrivate(companyId, category, page)` | GET | `/companies/{companyId}/posts` | `category=<category>`, `count=20`, `start=20*(page-1)` | none | Private company category view |
| `getCompanies(page)` | GET | `/companies/` | `count=20`, `search=`, `start=20*page` | none | Companies listing |
| `companyAutocompleteSearch(query)` | GET | `/companies/searchAutocomplete` | `q=<query>`, `subtype=0` | none | Company autocomplete |
| `postFollowState(body, companyId)` | POST | `/companies/{companyId}/followState` | none | follow-state payload | Follow/unfollow company |
| `getCompanyPinnedPosts(companyId)` | GET | `/companies/{companyId}/pinnedPosts` | none | none | Company pinned posts |

---

## Link Preview / Sharing

| function | method | endpoint | query params | request body | notes |
|---|---|---|---|---|---|
| `getOGPreview(url, checkRecentlyPostedFeedId?)` | POST | `/link/getPreview` | none | `{ url, checkRecentlyPostedFeedId? }` | Link unfurl / preview |
| `getPostInviteLink(postId)` | GET | `/post/{id}/shareURL` | unknown optional args from caller | none | Post share URL |
| `getCommentInviteLink(commentId)` | GET | `/comment/{id}/shareURL` | unknown optional args from caller | none | Comment share URL |
| `trackShare(postId, shareSourceId, shareSourceType, signType)` | POST | `/post/{postId}/trackShare` | none | `{ signType, shareSourceType, shareSourceId }` | Share analytics |

---

## Session / Config / Internal App Endpoints

| function | method | endpoint | query params | request body | notes |
|---|---|---|---|---|---|
| internal config fetch | GET | `/api/config` | none seen | none | Internal app endpoint |
| `setAuthKey(authKey)` | POST | `/api/session` | none | `{ authKey }` | Session/auth key set |
| `invalidateAuthKey()` | DELETE | `/api/session` | none | none | Session deletion |
| session endpoint 2 | DELETE | `/api/session2` | none | none | Secondary session deletion |
| amp endpoint | POST | `/api/amp` | none | `{ event_type:"$identify", user_id, device_id, event_properties:{}, appVersion, user_properties, platform }` | Analytics endpoint |
| timeout check | GET | `http://localhost:4000/api/timeout-check` | `time=<ms>` | none | Local timeout test endpoint referenced in bundle |

---

## Auth / User / Profile / Validation

| function / area | method | endpoint | query params | request body | notes |
|---|---|---|---|---|---|
| newsletter subscribe | POST | `/public/newsletter/subscribe` | none | subscription payload | Public newsletter signup |
| `getEducationSubjects()` | GET | `/education/subjects` | none | none | Education subjects list |
| `getIndustriesList()` | GET | `/crowd` | none | none | Industries / crowds list |
| `getPossiblyKnownPeople(email, code)` | POST | `/user/peopleYouMayKnow` | none | `{ email, code }` | People-you-may-know / invite flow |
| `getLocations(query)` | GET | `/location/search` | `q=<query>` | none | Location search |
| `searchProfessionalTitle(query)` | GET | `/titles/search` | `q=<query>` | none | Title search |
| `searchSpecialities(q, crowdId, division)` | GET | `/users/props/specialities` | `q`, `crowdId`, `division` | none | Speciality search |
| `searchSubSpecialities(q, crowdId, division)` | GET | `/users/props/subSpecialities` | `q`, `crowdId`, `division` | none | Sub-speciality search |
| `searchUniversities(q, crowdId, division)` | GET | `/users/props/universities` | `q`, `crowdId`, `division` | none | University search |
| `getPredefinedTitles(crowdId)` | GET | `/titles/predefined` | `crowdId` | none | Predefined titles |
| `sendValidationMessage(body)` | POST | `/user/validation/sendValidationMessage` | none | validation payload | Email/phone validation message |
| `validateMessageCode(phone, code)` | POST | `/user/validation/validateMessageCode` | none | `{ phone, code }` | Validate code |
| `validatePhoneProvider(phone, code)` | POST | `/user/providers/validate` | none | `{ provider:"phone", data:{ phone, phoneValidationCode } }` | Phone provider validation |
| `validateLinkedIn(apikey?)` | POST | `/user/providers/validate` | none | `{ provider:"linkedinv2", data:{ apikey? } }` | LinkedIn validation |
| `exchangeGoogleKey(code, state, redirectUrl="")` | GET | `/sso/googleKeyExchange` | `code`, `state`, `redirectUrl` | none | Google SSO exchange |
| `validateGoogle(accessToken)` | POST | `/user/providers/validate` | none | `{ provider:"google_web", data:{ accessToken } }` | Google validation |
| `validateProperties(body)` | POST | `/user/validateProperties` | none | properties payload | User property validation |
| `registerUser(body)` | POST | `/user/register` | none | registration payload | Registration |
| `loginUser(body)` | POST | `/user/login` | none | login payload | Login |
| `prefillNPI(npi, firstName, lastName)` | GET | `/users/prefill/npi/{npi}` | `firstName`, `lastName` | none | NPI prefill |
| `validateSession(body)` | POST | `/user/session` | none | session validation payload | Session validate |
| `appStartSessionValidate(body)` | POST | `/user/session` | custom header may include `x-forwarded-for` | session start payload | App-start session validate |
| link LinkedIn provider | POST | `/user/providers/link` | none | `{ provider:"linkedinv2", data:{ apikey } }` | Provider link flow |
| `updateUser(body)` | POST | `/user/update` | none | user update payload | User profile update |
| `logout()` | POST | `/user/logout` | none | `{}` | Logout |
| `confirmTermsOfUse()` | POST | `/user/confirmTermsOfUse` | none | `{}` | Confirm ToS |
| `confirmTOSAndMigrate()` | POST | `/user/confirmTermsOfUseForLegacyUser` | none | `{}` | Legacy ToS migration |
| `getYearInReviewData()` | GET | `/user/yearInReview` | none | none | Year in review |
| `updateChecklistTask(option)` | POST | `/user/checklist/markAsSeen` | none | `{ option }` | Onboarding/checklist marker |

---

## Notifications / User Feeds / Bowl Membership

| function | method | endpoint | query params | request body | notes |
|---|---|---|---|---|---|
| `getNotificationsCount()` | GET | `/user/notifications/count` | none | none | Notification count |
| `getNotifications()` | GET | `/user/notifications` | none | none | Notifications list |
| `getCurrentBowlsRemoveSuggestions()` | GET | `/user/currentBowls/removeSuggestions` | none | none | Suggested bowl removals |
| `getCurrentFeeds()` | GET | `/user/currentFeeds` | none | none | Current feeds |
| `followOrJoinBowl(feedId, followMode)` | POST | `/bowl/{feedId}/{follow|join}` | none | implicit/empty body in call site | Follow or join bowl |
| `dismissAllJoinRequests(feedId)` | POST | `/bowl/{feedId}/dismissAllJoinRequests` | none | `{}` | Dismiss all join requests |
| `reportBowl(feedId, body)` | POST | `/bowl/{feedId}/report` | none | report payload | Report bowl |
| `getBowlInviteLink(feedId)` | GET | `/bowl/{feedId}/inviteLink` | none | none | Bowl invite link |

---

## Student / Education Adjacent

| function | method | endpoint | query params | request body | notes |
|---|---|---|---|---|---|
| `searchEducation(entity, query)` | GET | `/education/{entity}/search` | `q=<query>` | none | Education search |
| `getStudentSpecialities(query)` | GET | `/users/props/specialities` | `crowdId=<STUDENT_CROWD>`, `division=students`, `q=<query>` | none | Student specialities |
| `getPeopleYouMayKnow(email, code)` | POST | `/user/peopleYouMayKnow` | none | `{ email, code }` | Duplicates general people-you-may-know flow |

---

## Error / State Clues Relevant to Recon

### Thread-related error codes seen in client logic
- `LOVE_SCORE_LOVER_THAN_REQUIRED`
- `DIRECT_MESSAGES_DISABLED`
- `NUMBER_OF_THREADS_EXCEEDED`
- `COULD_NOT_INITIATE_THREAD`

### Thread configuration loaded from session state
- `threadsConfiguration`
- `threadConfigs.minLoveScore`

### Thread object fields referenced client-side
- `_id`
- `users`
- `creatorId`
- `usersState`
- `messages`
- `lastOpen`
- `sourceFeed`
- `sourceContent`
- `threadState.lastMessageDate`
- `threadState.firstMessageSent`

### Message object fields referenced client-side
- `date`
- `threadId`
- `internalUserId`
- `type`

### Thread member fields referenced client-side
- `userId`
- `internalUserId`
- `accepted`
- `sign.text`
- `sign.type`
