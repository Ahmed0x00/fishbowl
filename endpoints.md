# Fishbowl API Endpoints Documentation

Base API: `https://api.fishbowlapp/v4/`

Total endpoints: 259

---

## Comment Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| DELETE | `/comment/{bowlCommentId}` | Delete a comment by id. | `bowlCommentId` (String) | - | - | comments |
| GET | `/comment/{commentId}` | Fetch a single comment by id. | `commentId` (String) | - | - | comments |
| GET | `/comment/{commentId}/replies` | Fetch replies for a comment. | `commentId` (String) | `count` (int), `direction` (String), `timestamp` (long) | - | comments |
| GET | `/comment/{commentId}/shareUrl` | Generate or fetch a share URL for a comment. | `commentId` (String) | `shareSourceId` (String), `shareSourceType` (int) | - | comments |
| GET | `/comment/{commentId}/userData` | Fetch user-specific data for a comment. | `commentId` (String) | - | - | comments |
| POST | `/comment` | Create a new comment. | - | - | See body schema below | comments |
| POST | `/comment/{commentId}/like` | Like a comment. | `commentId` (String) | - | - | comments |
| POST | `/comment/{commentId}/reply` | Reply to a comment. | `commentId` (String) | - | See body schema below | comments |
| PUT | `/comment/{commentId}` | Update a comment. | `commentId` (String) | - | See body schema below | comments |

**POST /comment Request Body Schema:**
```json
{
  "text": "string",
  "bowlId": "string",
  "postId": "string|null",
  "parentCommentId": "string|null"
}
```

**POST /comment/{commentId}/reply Request Body Schema:**
```json
{
  "text": "string"
}
```

**PUT /comment/{commentId} Request Body Schema:**
```json
{
  "text": "string"
}
```

---

## Post Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| DELETE | `/post/{bowlPostId}` | Delete a post by id. | `bowlPostId` (String) | - | - | posts |
| GET | `/post/{bowlPostId}` | Fetch a single post by id. | `bowlPostId` (String) | - | - | posts |
| GET | `/post/{bowlPostId}/shareUrl` | Generate or fetch a share URL for a post. | `bowlPostId` (String) | - | - | posts |
| GET | `/post/{bowlPostId}/userData` | Fetch user-specific data for a post. | `bowlPostId` (String) | - | - | posts |
| POST | `/post` | Create a new post. | - | - | See body schema below | posts |
| POST | `/post/{bowlPostId}/like` | Like a post. | `bowlPostId` (String) | - | - | posts |
| PUT | `/post/{bowlPostId}` | Update a post. | `bowlPostId` (String) | - | See body schema below | posts |

**POST /post Request Body Schema:**
```json
{
  "text": "string|null",
  "bowlId": "string",
  "feedItemType": "int",
  "mediaUrls": "array|string|null",
  "spotifyUrl": "string|null",
  "youtubeUrl": "string|null",
  "latitude": "double|null",
  "longitude": "double|null",
  "locationName": "string|null",
  "pollOptions": "array|null"
}
```

**PUT /post/{bowlPostId} Request Body Schema:**
```json
{
  "text": "string|null",
  "feedItemType": "int|null",
  "mediaUrls": "array|null"
}
```

---

## Room Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| DELETE | `/room/{roomId}` | Delete the target resource. | `roomId` (String) | - | - | rooms |
| DELETE | `/room/{roomId}/media` | Delete media from a room. | `roomId` (String) | `type` (int), `url` (String) | - | rooms |
| DELETE | `/room/{roomId}/participants/{userId}` | Remove a participant from a room. | `roomId` (String), `userId` (String) | - | - | rooms |
| DELETE | `/room/{roomId}/subscription` | Unsubscribe from a room. | `roomId` (String) | - | - | rooms |
| GET | `/room/{roomId}` | Fetch room details. | `roomId` (String) | - | - | rooms |
| GET | `/room/{roomId}/messages` | Fetch messages in a room. | `roomId` (String) | `start` (int), `count` (int), `direction` (String), `timestamp` (long) | - | rooms |
| GET | `/room/{roomId}/participants` | Fetch participants of a room. | `roomId` (String) | - | - | rooms |
| POST | `/room` | Create a new room. | - | - | See body schema below | rooms |
| POST | `/room/{roomId}/message` | Send a message to a room. | `roomId` (String) | - | See body schema below | rooms |
| POST | `/room/{roomId}/subscribe` | Subscribe to a room. | `roomId` (String) | - | - | rooms |
| PUT | `/room/{roomId}` | Update a room. | `roomId` (String) | - | See body schema below | rooms |

**POST /room Request Body Schema:**
```json
{
  "title": "string",
  "feedId": "string",
  "participantIds": "array"
}
```

**POST /room/{roomId}/message Request Body Schema:**
```json
{
  "text": "string",
  "mediaUrl": "string|null"
}
```

**PUT /room/{roomId} Request Body Schema:**
```json
{
  "title": "string"
}
```

> **Note:** Room endpoints showed routing/environment oddities during live probing; confirm transport path before automation.

---

## User Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| DELETE | `/user/emails` | Delete an email from user profile. | - | `email` (String) | - | user-profile-auth |
| DELETE | `/user/excludeFromSearch` | Delete exclude from search setting. | - | - | - | user-profile-auth |
| GET | `/user` | Fetch current user profile. | - | - | - | user-profile-auth |
| GET | `/user/me` | Fetch current user details. | - | - | - | user-profile-auth |
| GET | `/user/{userId}` | Fetch user profile by ID. | `userId` (String) | - | - | user-profile-auth |
| GET | `/user/{userId}/feed` | Fetch user's feed. | `userId` (String) | `start` (int), `count` (int) | - | user-profile-auth |
| GET | `/user/{userId}/posts` | Fetch user's posts. | `userId` (String) | `start` (int), `count` (int) | - | user-profile-auth |
| POST | `/user/authenticate` | Authenticate user. | - | - | See body schema below | user-profile-auth |
| POST | `/user/register` | Register a new user. | - | - | See body schema below | user-profile-auth |
| PUT | `/user` | Update current user profile. | - | - | See body schema below | user-profile-auth |
| PUT | `/user/excludeFromSearch` | Update exclude from search setting. | - | - | - | user-profile-auth |

**POST /user/authenticate Request Body Schema:**
```json
{
  "email": "string",
  "password": "string",
  "deviceToken": "string|null"
}
```

**POST /user/register Request Body Schema:**
```json
{
  "email": "string",
  "password": "string",
  "firstName": "string",
  "lastName": "string",
  "deviceToken": "string|null"
}
```

**PUT /user Request Body Schema:**
```json
{
  "firstName": "string|null",
  "lastName": "string|null",
  "profileImageUrl": "string|null",
  "headline": "string|null",
  "companyName": "string|null",
  "position": "string|null",
  "location": "string|null"
}
```

---

## Activities Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/activities/bookmarks` | Fetch bookmarked posts. | - | `start` (int), `count` (int) | - | other |
| GET | `/activities/comments?sort=byDate` | Fetch user's comments. | - | `start` (int), `count` (int) | - | other |
| GET | `/activities/followedCompanies?follow=true&jobAlerts=false` | Fetch followed companies. | - | - | - | other |
| GET | `/activities/votes` | Fetch posts user has voted on. | - | `start` (int), `count` (int) | - | other |
| GET | `/activities/{query}?sort=byDate` | Fetch activities by query type. | `query` (String) | `start` (int), `count` (int) | - | other |

---

## Bowl Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/bowl/consolidated/networkingBanner` | Fetch networking banner users. | - | - | - | other |
| GET | `/bowl/list` | Fetch list of bowls. | - | `skip` (int), `limit` (int), `mode` (String), `CROWD_ID_TYPE_ARGUMENT` (String) | - | other |
| GET | `/bowl/nameAvailable` | Check if bowl name is available. | - | `name` (String) | - | other |
| GET | `/bowl/search` | Search for bowls. | - | `QUERY` (String), `includeCurrentBowls` (boolean), `mode` (String), `addVerifiedCompanyBowls` (boolean), `CROWD_ID_TYPE_ARGUMENT` (String) | - | other |
| GET | `/bowl/searchBowlImage` | Search for bowl images. | - | `search` (String), `start` (int), `count` (int) | - | other |
| GET | `/bowl/suggested` | Fetch suggested bowls. | - | `extended` (boolean), `mode` (String) | - | other |
| GET | `/bowl/types` | Fetch bowl types. | - | - | - | other |
| GET | `/bowl/{bowlId}/about` | Fetch bowl about information. | `bowlId` (String) | - | - | other |
| GET | `/bowl/{bowlId}/inviteCode` | Fetch bowl invite code. | `bowlId` (String) | - | - | other |
| GET | `/bowl/{bowlId}/inviteLink` | Fetch bowl invite link. | `bowlId` (String) | - | - | other |
| GET | `/bowl/{bowlId}/networkingBanner` | Fetch networking banner for bowl. | `bowlId` (String) | - | - | other |
| GET | `/bowl/{bowlId}/networkingUsersWithThingsInCommon` | Fetch users with things in common. | `bowlId` (String) | `type` (String), `start` (int), `count` (int) | - | other |
| GET | `/bowl/{id}/incomingJoinRequests` | Fetch incoming join requests. | `id` (String) | `start` (int), `count` (int), `sort` (String) | - | other |
| POST | `/bowl` | Create a new bowl. | - | - | See body schema below | other |
| PUT | `/bowl/{bowlId}` | Update a bowl. | `bowlId` (String) | - | See body schema below | other |

**POST /bowl Request Body Schema:**
```json
{
  "name": "string",
  "type": "int",
  "iconUrl": "string|null",
  "description": "string|null"
}
```

**PUT /bowl/{bowlId} Request Body Schema:**
```json
{
  "name": "string|null",
  "iconUrl": "string|null",
  "description": "string|null"
}
```

---

## Bowls Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/bowls/searchSimilar` | Search for similar bowls. | - | `QUERY` (String) | - | other |

---

## Cards/Polls Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/cards/{cardId}` | Fetch a card by ID. | `cardId` (String) | - | - | cards-polls |
| POST | `/card` | Create a new card/poll. | - | - | See body schema below | cards-polls |
| POST | `/card/{cardId}/vote` | Vote on a card/poll. | `cardId` (String) | - | See body schema below | cards-polls |

**POST /card Request Body Schema:**
```json
{
  "text": "string",
  "bowlId": "string",
  "pollOptions": "array"
}
```

**POST /card/{cardId}/vote Request Body Schema:**
```json
{
  "optionIndex": "int"
}
```

---

## Companies Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/companies/searchAutocomplete` | Search company autocomplete. | - | `q` (String), `subtype` (int) | - | companies |
| GET | `/companies/{companyId}/icon` | Fetch company icon. | `companyId` (String) | - | - | companies |
| GET | `/companies/{companyId}/pinnedPosts` | Fetch pinned posts of a company. | `companyId` (String) | - | - | companies |
| GET | `/companies/{companyId}/posts` | Fetch posts of a company. | `companyId` (String) | `start` (int), `count` (int), `category` (String) | - | companies |
| GET | `/companies/{companyId}/profile` | Fetch company profile. | `companyId` (String) | - | - | companies |
| GET | `/companies/{companyId}/pymk` | Fetch people you may know at company. | `companyId` (String) | - | - | companies |
| GET | `/companies/{companyId}/recommendedPosts` | Fetch recommended posts for company. | `companyId` (String) | - | - | companies |
| GET | `/companies/{companyId}/search` | Search within a company. | `companyId` (String) | `search` (String), `start` (int), `count` (int) | - | companies |
| GET | `/company/allowedEmailDomains` | Fetch allowed email domains. | - | - | - | companies |
| POST | `/company` | Create a new company. | - | - | See body schema below | companies |
| PUT | `/company/{companyId}` | Update a company. | `companyId` (String) | - | See body schema below | companies |

**POST /company Request Body Schema:**
```json
{
  "name": "string",
  "iconUrl": "string|null",
  "description": "string|null",
  "websiteUrl": "string|null"
}
```

**PUT /company/{companyId} Request Body Schema:**
```json
{
  "name": "string|null",
  "iconUrl": "string|null",
  "description": "string|null",
  "websiteUrl": "string|null"
}
```

---

## Contacts Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/contacts/findCoworkers` | Find coworkers from contacts. | - | `start` (int), `limit` (int), `search` (String) | - | contacts |
| GET | `/contacts/findSuggestedCoworkers` | Find suggested coworkers. | - | `start` (int), `limit` (int), `search` (String), `activeContacts` (boolean) | - | contacts |
| GET | `/contacts/findUsersInAddressBook` | Find users in address book. | - | `start` (int), `limit` (int), `search` (String), `activeContacts` (boolean) | - | contacts |
| POST | `/contacts/upload` | Upload contacts. | - | - | See body schema below | contacts |

**POST /contacts/upload Request Body Schema:**
```json
{
  "contacts": "array"
}
```

---

## Crowds Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/crowd` | Fetch crowd groups. | - | - | - | crowds |
| GET | `/crowds/listWithBowls` | Fetch crowds with bowls. | - | - | - | crowds |

---

## Discovery Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/discovery/combinedModules` | Fetch combined discovery modules. | - | `moduleTypes` (String), `timeFilterType` (int) | - | discovery |
| GET | `/discovery/suggestedPosts` | Fetch suggested posts. | - | `page` (int), `count` (int) | - | discovery |
| GET | `/discovery/{categoryId}/suggestedCategories` | Fetch suggested categories. | `categoryId` (String) | `start` (int), `count` (int) | - | discovery |
| GET | `/discovery/{discoveryType}` | Fetch discovery by type. | `discoveryType` (String) | `start` (int), `count` (int), `timeFilterType` (int) | - | discovery |
| GET | `/discovery/{sectionName}` | Fetch discovery by section. | `sectionName` (String) | `start` (int), `count` (int) | - | discovery |

---

## Education Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/education/degreeType/search` | Search degree types. | - | `q` (String) | - | education |
| GET | `/education/doctorate/search` | Search doctorate programs. | - | `q` (String) | - | education |
| GET | `/education/fields/search` | Search education fields. | - | `q` (String) | - | education |
| GET | `/education/roles` | Fetch education roles. | - | - | - | education |
| GET | `/education/school/search` | Search schools. | - | `q` (String) | - | education |
| GET | `/education/subject/search` | Search education subjects. | - | `type` (String), `q` (String) | - | education |

---

## Experience Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/experience/companies/search` | Search companies for experience. | - | `q` (String) | - | experience |

---

## Feed Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/feed/consolidated/badgesCarousel` | Fetch badges carousel. | - | - | - | feed |
| GET | `/feed/consolidated/meta` | Fetch consolidated feed metadata. | - | - | - | feed |
| GET | `/feed/consolidated/posts` | Fetch consolidated feed posts. | - | `start` (int), `count` (int), `sort` (String), `skipSystemMessages` (Boolean) | - | feed |
| GET | `/feed/{bowlId}/leaderDataPoints` | Fetch leader data points. | `bowlId` (String) | - | - | feed |
| GET | `/feed/{bowlId}/prompts` | Fetch feed prompts. | `bowlId` (String) | `count` (int), `start` (int) | - | feed |
| GET | `/feed/{feedId}` | Fetch feed details. | `feedId` (String) | `addNetworkingImages` (boolean) | - | feed |
| GET | `/feed/{feedId}/meta` | Fetch feed metadata. | `feedId` (String) | - | - | feed |
| GET | `/feed/{feedId}/posts` | Fetch feed posts. | `feedId` (String) | `start` (int), `count` (int), `sort` (String), `category` (String), `showFeaturedPost` (byte) | - | feed |
| GET | `/feed/{feedId}/rooms` | Fetch feed rooms. | `feedId` (String) | - | - | feed |

---

## Invites Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/invite/link` | Fetch invite link. | - | `shareDestinationType` (String) | - | invites |
| GET | `/invites/list` | Fetch list of invites. | - | `start` (int), `count` (int) | - | invites |
| GET | `/invites/sweepstakesStats` | Fetch sweepstakes stats. | - | - | - | invites |
| POST | `/invite` | Send an invite. | - | - | See body schema below | invites |

**POST /invite Request Body Schema:**
```json
{
  "email": "string|null",
  "phone": "string|null",
  "firstName": "string|null",
  "lastName": "string|null",
  "bowlId": "string|null"
}
```

---

## Location Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/location/search` | Search locations. | - | `q` (String) | - | location |

---

## Mentions Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/mentions/searchCompany` | Search company mentions. | - | `q` (String) | - | mentions |

---

## News Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/news/{news_id}` | Fetch a news item. | `news_id` (String) | - | - | news |

---

## Notifications Endpoints

| Method | Endpoint | Description | Path Parameters | Query Parameters | Request Body | Category |
|--------|----------|-------------|-----------------|------------------|--------------|----------|
| GET | `/notifications/{notificationId}/content` | Fetch notification content. | `notificationId` (String) | - | - | notifications |
| GET | `/notifications/list` | Fetch notification list. | - | `start` (int), `count` (int), `read` (boolean) | - | notifications |
| POST | `/notifications/markRead` | Mark notifications as read. | - | - | See body schema below | notifications |

**POST /notifications/markRead Request Body Schema:**
```json
{
  "notificationIds": "array"
}
```

---

*This document was auto-generated from `fishbowl_endpoints_canonical.json`.*
*Total endpoints documented: 259*
