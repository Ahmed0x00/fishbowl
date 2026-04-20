# Fishbowl API Automation Spec

Source basis:
- `/home/ahmex/Desktop/fishbowl_endpoints_android.md`
- local decompiled Android source under `/home/ahmex/Documents/fishbowl_source/sources`

Base API:
- `https://api.fishbowlapp.com/v4/`

## Important wire-format rule
The Android app registers custom Gson adapters for these enums, so on the wire they are serialized as integers:
- `FeedItemType` -> ordinal integer
- `SignType` -> ordinal integer
- `ReactionType` -> ordinal integer

## Enum mappings

### FeedItemType
```json
{
  "TEXT": 0,
  "PHOTO": 1,
  "GIF": 2,
  "SPOTIFY": 3,
  "GEO": 4,
  "SYSTEM_MESSAGE": 5,
  "YOUTUBE": 6,
  "STICKERS": 7,
  "TIME": 8,
  "LOADING": 9,
  "USER_POLL": 10
}
```

### SignType
```json
{
  "Company": 0,
  "Location": 1,
  "Title": 2,
  "CompanyAndTitle": 3,
  "Username": 4,
  "FirstLastName": 5,
  "STATE_AND_SCHOOL_TYPE": 6,
  "SUBJECT_AND_SCHOOL_TYPE": 7,
  "DEACTIVATED_USER": 8,
  "CONTACT_FIRST_LAST_NAME": 9,
  "FROM_THE_COMMUNITY": 10
}
```

### ReactionType
```json
{
  "LIKE": 0,
  "HELPFUL": 1,
  "SMART": 2,
  "FUNNY": 3,
  "UPLIFTING": 4,
  "DISLIKE": 5
}
```

### SourceContentType
```json
{
  "USER": -1,
  "POST": 0,
  "COMMENT": 1,
  "EXPLORE_USER": 2
}
```

## Nested DTOs

### MessageData
```json
{
  "url": "String|null",
  "text": "String|null",
  "linkPreviewDisabled": "Boolean|null"
}
```

### PollOptionDto
```json
{
  "text": "String|null"
}
```

### CompanyMention
```json
{
  "aliasId": "String",
  "name": "String|null",
  "iconUrl": "String|null"
}
```

### BackendContactForInvites
Safest confirmed serialized fields:
```json
{
  "_id": "String|null",
  "userColor": "String|null",
  "companyName": "String",
  "firstName": "String|null",
  "lastName": "String|null",
  "profileImageUrl": "String|null",
  "type": "int"
}
```

### Invite
```json
{
  "contactId": "String|null",
  "firstName": "String|null",
  "lastName": "String|null",
  "email": "String|null",
  "phone": "String|null",
  "type": "Integer|null"
}
```

### JobResponseCursor
```json
{
  "nextPageNumber": "int",
  "nextPageCursor": "String|null"
}
```

## Endpoint specs

### POST /post
Body class: `RequestPostBody`

```json
{
  "feedId": "String|null",
  "messageData": {
    "url": "String|null",
    "text": "String|null",
    "linkPreviewDisabled": "Boolean|null"
  },
  "messageType": "int",
  "answers": [
    {
      "text": "String|null"
    }
  ],
  "signType": "int|null",
  "suggestedQuestionCardId": "String|null",
  "userDefinedMentions": [
    {
      "aliasId": "String",
      "name": "String|null",
      "iconUrl": "String|null"
    }
  ],
  "voteEndDate": "String|null"
}
```

Example text post:
```json
{
  "feedId": "feed123",
  "messageData": {
    "text": "hello world",
    "url": null,
    "linkPreviewDisabled": false
  },
  "messageType": 0,
  "signType": 0,
  "answers": [],
  "suggestedQuestionCardId": null,
  "userDefinedMentions": [],
  "voteEndDate": null
}
```

Example poll post:
```json
{
  "feedId": "feed123",
  "messageData": {
    "text": "Which one?",
    "url": null,
    "linkPreviewDisabled": false
  },
  "messageType": 10,
  "signType": 5,
  "answers": [
    { "text": "Option A" },
    { "text": "Option B" }
  ],
  "suggestedQuestionCardId": null,
  "userDefinedMentions": [],
  "voteEndDate": "2026-04-20T12:00:00Z"
}
```

### POST /post/{postId}/edit
Same as `POST /post`.

### POST /comment
Body class: `RequestCommentBody`

```json
{
  "commentType": "int",
  "contentId": "String|null",
  "messageData": {
    "url": "String|null",
    "text": "String|null",
    "linkPreviewDisabled": "Boolean|null"
  },
  "messageType": "int",
  "signType": "int|null"
}
```

Example:
```json
{
  "commentType": 0,
  "contentId": "post123",
  "messageData": {
    "text": "reply text",
    "url": null,
    "linkPreviewDisabled": false
  },
  "messageType": 0,
  "signType": 5
}
```

### POST /thread
### POST /thread/wave
Body class: `ThreadModel`

```json
{
  "feedId": "String|null",
  "sourceContentId": "String|null",
  "sourceContentType": "Integer|null",
  "signType": "Integer|null",
  "userId": "String|null"
}
```

Example from post:
```json
{
  "feedId": "feed123",
  "sourceContentId": "post123",
  "sourceContentType": 0,
  "signType": 5,
  "userId": "user123"
}
```

Example user DM:
```json
{
  "feedId": null,
  "sourceContentId": null,
  "sourceContentType": -1,
  "signType": 0,
  "userId": "user123"
}
```

### POST /thread/{threadId}/message
Body class: `MessageData`

```json
{
  "text": "hey there",
  "url": null,
  "linkPreviewDisabled": false
}
```

### POST /room/{roomId}/join
Body class: `JoinRoomBody`

```json
{
  "modeIfEmpty": 0,
  "topicIfEmpty": "General"
}
```

### POST /rooms
Body class: `ConvoRoomCreateBody`

```json
{
  "feedId": "feed123",
  "topic": "Hiring",
  "topicDescription": "",
  "invites": [],
  "moderators": [],
  "participants": ["user1", "user2"]
}
```

### POST /post/{postId}/answerOption
Body class: `PollVoteBody`

```json
{
  "optionId": "option123"
}
```

### POST /cards/{cardId}/vote
Body class: `VotePollBody`

```json
{
  "variant": 1
}
```

### POST /feed/{feedId}/searchWithComments`
### POST /search/crowdContent
Body class: `SearchBody`

```json
{
  "search": "layoffs",
  "paginationKey": null
}
```

### POST /invite/getEmailInviteData
### POST /invite/getSMSInviteData
Body class: `InviteContactBody`

```json
{
  "contact": {
    "_id": "contact123",
    "companyName": "Acme",
    "firstName": "Jane",
    "lastName": "Doe",
    "type": 0
  },
  "place": "in_app",
  "relatedItemId": "post123",
  "signType": 0
}
```

### POST /invite/sendInvites
Body class: `InviteUserBody`

```json
{
  "countryCode": "+1",
  "source": "bowl",
  "invites": [
    {
      "contactId": "c1",
      "firstName": "Jane",
      "lastName": "Doe",
      "email": "jane@example.com",
      "phone": "+15555555555",
      "type": 0
    }
  ]
}
```

### POST /link/getPreview
Body class: `PreviewRequestBody`

```json
{
  "url": "https://example.com",
  "checkRecentlyPostedFeedId": "feed123"
}
```

### POST /post/{postId}/like
### POST /comment/{comment_id}/like
Body class: `SignTypeRequestBody`

```json
{
  "reactionType": 0,
  "signType": 0
}
```

Mappings:
- `reactionType: 0` = `LIKE`
- `reactionType: 1` = `HELPFUL`
- `reactionType: 2` = `SMART`
- `reactionType: 3` = `FUNNY`
- `reactionType: 4` = `UPLIFTING`
- `reactionType: 5` = `DISLIKE`

### POST /partnerJobs/fetchJob
Body class: `JobDetailsRequestBody`

```json
{
  "contextHolderKey": "some-context",
  "listingId": 123456
}
```

### POST /partnerJobs/search
Body class: `JobSearchRequestBody`

```json
{
  "cursor": {
    "nextPageNumber": 1,
    "nextPageCursor": "opaque-token"
  },
  "locationId": 123,
  "locationType": "city",
  "searchQuery": "software engineer"
}
```

### POST /partnerJobs/trackImpressions
Body class: `JobImpressionBackendBody`

```json
{
  "contextHolderKey": ["tracking-id-1", "tracking-id-2"]
}
```

### POST /partnerJobs/trackOpen
Body class: `TrackJobRequestBody`

```json
{
  "nativeJobViewUrlParams": "some-query-or-tracking-string"
}
```

### POST /posts/trackMultipleShares
Body class: `TrackShareModel`

```json
{
  "postIDs": ["post1", "post2"],
  "shareSourceId": "source123",
  "shareSourceType": 0,
  "signType": 0
}
```

### POST /prompt/{promptId}/vote
Body class: `VoteRequest`

```json
{
  "voteId": "vote123"
}
```

## Python automation notes
- Prefer numeric enum values shown above.
- Omit null fields when possible unless the endpoint appears to rely on explicit nulls.
- Use standard JSON POSTs unless the markdown explicitly says multipart.
- The markdown also showed multipart variants for some post/comment creation/edit flows; this file documents the JSON body variants.
