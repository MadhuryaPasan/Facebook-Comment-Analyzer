# Facebook Graph API — Posts Response & Paging Guide

_As of 2026-12-02_

## Overview

One request to `/{page-id}/posts` returns one page of the newest posts, never all of them; you follow `paging.next` until it disappears to get the rest. This guide explains every value in that response so a new developer on the Facebook comment-analysis project can read it without guessing.

It covers the request parameters, the response shape, each post field, the paging values, and the loop for fetching all posts. Comments and replies use the same `data` + `paging` shape, so the paging rules apply to them too.

## The request

Posts come from a GET to the Page's `posts` edge, with the fields you want listed explicitly:

```
GET https://graph.facebook.com/v27.0/{page-id}/posts
    ?fields=id,message,story,created_time,updated_time,permalink_url,status_type,
            full_picture,shares,parent_id,
            comments.summary(true).limit(0),
            reactions.summary(total_count).limit(0)
    &limit=100
    &access_token={page-access-token}
```

| Parameter | Example | What it does |
| --- | --- | --- |
| `fields` | `id,message,created_time` | Which fields each post returns. Without it you get only the defaults (`id`, `message`, `created_time`, `story`). Once you pass it, only the listed fields come back |
| `limit` | `100` | Maximum posts per page. Default is about 25; Meta may return fewer even when more pages exist |
| `access_token` | Page access token | Authenticates the request. Must be a Page token for this Page, not a User token |
| `since` / `until` | Unix timestamp | Optional date range, e.g. only posts after your last sync |

Use `/{page-id}/posts` for posts the Page published. Use `/{page-id}/feed` if you also want posts that visitors wrote on the Page.

## Response structure

Every response has exactly two top-level keys: `data`, the posts on this page, and `paging`, the navigation to other pages. `paging` is not post data and is never stored.

Example with `limit=2` (values are illustrative; the token in `next` is replaced by `...`):

```json
{
  "data": [
    {
      "id": "1403723142829428_122114969001533765",
      "message": "New chocolate cake available from today!",
      "created_time": "2026-11-30T06:51:08+0000",
      "updated_time": "2026-12-02T13:55:10+0000",
      "permalink_url": "https://www.facebook.com/1403723142829428/posts/122114969001533765",
      "status_type": "added_photos",
      "full_picture": "https://scontent.xx.fbcdn.net/v/t39.30808-6/12345_n.jpg?oh=...",
      "shares": { "count": 4 },
      "comments": {
        "data": [],
        "summary": { "order": "ranked", "total_count": 12, "can_comment": true }
      },
      "reactions": {
        "data": [],
        "summary": { "total_count": 37, "viewer_reaction": "NONE" }
      }
    },
    {
      "id": "1403723142829428_122114961234567890",
      "message": "We'll be at Lanka Food Fest this weekend!",
      "story": "Kandy Bakes shared Lanka Food Fest's post.",
      "created_time": "2026-11-25T11:00:00+0000",
      "updated_time": "2026-11-26T08:10:42+0000",
      "permalink_url": "https://www.facebook.com/1403723142829428/posts/122114961234567890",
      "status_type": "shared_story",
      "parent_id": "222333444555_987654321",
      "comments": {
        "data": [],
        "summary": { "order": "ranked", "total_count": 0, "can_comment": true }
      },
      "reactions": {
        "data": [],
        "summary": { "total_count": 5, "viewer_reaction": "NONE" }
      }
    }
  ],
  "paging": {
    "cursors": { "before": "QVFI...", "after": "QVFI..." },
    "next": "https://graph.facebook.com/v27.0/1403723142829428/posts?...&after=QVFI..."
  }
}
```

The two posts carry different fields: the first has `full_picture` and `shares`, the second has `story` and `parent_id`. Optional fields appear only when they apply, and JSON key order is not guaranteed, so always read fields by name.

## Post fields

Only `id` and `created_time` are guaranteed on every post; treat every other field as optional (`None` when missing) in models and database columns.

| Field | Type | Always present | Meaning | Notes for developers |
| --- | --- | --- | --- | --- |
| `id` | string | Yes | Post ID in the form `{page_id}_{post_id}` | Use the full string as the primary key and for `/{id}/comments` |
| `created_time` | ISO datetime, UTC | Yes | When the post was published | `+0000` = UTC; Sri Lanka time is +05:30. Store as `TIMESTAMPTZ` |
| `message` | string | No | Text the Page typed | Missing for posts with no typed text, e.g. a photo with no caption |
| `story` | string | No | Sentence Facebook generates to describe an activity, e.g. "... updated their cover photo." | System text, not opinion; use as a label, never as analysis input |
| `updated_time` | ISO datetime, UTC | No | Last change to the post or its activity | Changes when new comments arrive; use it to find posts with new activity |
| `permalink_url` | string | No | Public link to the post on Facebook | Good for a "view on Facebook" link in a UI |
| `status_type` | string | No | Kind of post: `added_photos`, `added_video`, `shared_story`, `mobile_status_update`, `created_event` | Use it to treat post types differently |
| `full_picture` | string | No | URL of the post's main image | Signed URL that expires; download the image if you need it later |
| `shares` | object `{count}` | No | Number of times the post was shared | Missing when never shared; treat as 0 |
| `parent_id` | string | No | ID of the original post this post came from, e.g. a shared post | Empty on normal posts and on shared links |
| `comments.summary.total_count` | int | When requested | Number of comments, including replies | `comments.data` is empty because of `.limit(0)`; fetch comments separately |
| `comments.summary.order` | string | When requested | Default comment order for this post, e.g. `ranked` | Set `order` yourself when fetching comments |
| `comments.summary.can_comment` | bool | When requested | Whether the Page can comment on the post | |
| `reactions.summary.total_count` | int | When requested | Total of all reaction types | Like, Love, Care, Haha, Wow, Sad, Angry combined |
| `reactions.summary.viewer_reaction` | string | When requested | How the token owner (your Page) reacted | `NONE` = no reaction |

### message vs story

`message` is written by a person; `story` is written by Facebook. A post can have either, both, or neither:

| Post | `message` | `story` |
| --- | --- | --- |
| Normal text post | "New chocolate cake available from today!" | none |
| Cover photo change, no caption | none | "Kandy Bakes updated their cover photo." |
| Shared post with a caption | "We'll be at Lanka Food Fest this weekend!" | "Kandy Bakes shared Lanka Food Fest's post." |
| Photos uploaded, no caption | none | "Kandy Bakes added 3 new photos." |

On a shared post, `message` is only the Page's caption; the shared content itself is in `attachments`, which must be requested separately (`attachments{type,url,title,description}`).

## Paging values

Posts are returned newest first, one page at a time; the `paging` object tells you how to reach the neighbouring pages. This is cursor-based pagination.

| Value | Where | Meaning | When it is missing |
| --- | --- | --- | --- |
| `limit` | Request parameter | Maximum items per page (default about 25, use 100) | Not in the response |
| `data` | Response, top level | The items on the current page only | Never missing; an empty list `[]` when there is nothing |
| `paging.cursors.after` | Response | Opaque pointer to the end of this page; leads to older posts | Rarely; on an empty response |
| `paging.cursors.before` | Response | Opaque pointer to the start of this page; leads to newer posts | Rarely; on an empty response |
| `paging.next` | Response | Complete URL for the next, older page: the original request plus `&after=<cursor>` | On the last page. This is the stop signal |
| `paging.previous` | Response | Complete URL for the previous, newer page | On the first page |

### Why "after" means older

The names describe position in the list, not time. Facebook sorts all posts into one list from newest to oldest and cuts it into pages. `after` points further down that list, which is older; `before` points further up, which is newer.

```
Newest ──────────────────────────────────────────────────────────► Oldest

┌────────────────────────┐        ┌──────────────┐        ┌──────────────┐
│ Page 1 (first request) │ ─────► │    Page 2    │ ─────► │ Page 3 (last)│
│     Posts 5 and 4      │  next  │ Posts 3 and 2│  next  │    Post 1    │
└────────────────────────┘        └──────────────┘        └──────────────┘
                                                           no next: stop

after cursor  = end of a page;   next uses it to fetch the following, older page
before cursor = start of a page; previous uses it to fetch the newer page before it
```

Each `next` URL carries the `after` cursor of the page before it; page 3 has no `next`, so the loop ends there.

### Rules for cursors

- Cursors are opaque strings. Never decode, edit or build them; pass them back exactly as received.
- Request `paging.next` exactly as it is. It already contains `fields`, `limit`, the cursor and the access token, so adding parameters again duplicates them.
- `paging.next` contains the access token. Never log it, print it in shared output, or paste it anywhere.

## Getting all posts

There is no single request for all posts: request the first page, then keep requesting `paging.next` until a response has no `next`.

1. Request `/{page-id}/posts` with `fields`, `limit` and `access_token`.
2. Add the response's `data` to your results, or save each post as it arrives.
3. If `paging.next` exists, request that URL with no extra parameters and go back to step 2.
4. If `paging.next` is missing, stop: you have reached the oldest post.

Stop on a missing `next`, never on a short page. Meta can return fewer than `limit` items on a page that is not the last.

### Walkthrough: 5 posts with `limit=2`

| Page | How it is requested | `data` | `next` | `previous` |
| --- | --- | --- | --- | --- |
| 1 | First request | Post 5 (newest), Post 4 | Present | Missing |
| 2 | `next` URL from page 1 | Post 3, Post 2 | Present | Present |
| 3 | `next` URL from page 2 | Post 1 (oldest) | Missing, so the loop stops | Present |

The combined result is one list, newest to oldest: Post 5, 4, 3, 2, 1. With `limit=100`, a Page with 350 posts takes 4 requests (100 + 100 + 100 + 50).

### Why cursors, not page numbers

Offset paging (`?page=3`, `?offset=200`) shifts when a new post is published mid-run, so items get skipped or repeated. A cursor always continues from exactly where the last page ended. The same `data` + `paging` shape and the same loop work for comments, replies, reactions and shares.

## Common mistakes and tips

| Mistake | What goes wrong | Do this instead |
| --- | --- | --- |
| Logging or pasting a full `paging.next` URL | It contains the access token, so anyone who sees it can read the Page | Log only the post count or the cursor; regenerate the token if one leaks |
| Stopping when a page has fewer than `limit` items | Posts after that page are silently skipped | Stop only when `paging.next` is missing |
| Reading `post["message"]` directly | `KeyError` on photo-only, shared and activity posts | Use `post.get("message")`, or an optional model field |
| Treating `comments.summary.total_count` as the comments | You get a number, not the comment text | Fetch `/{post-id}/comments` for posts whose count is above 0 |
| Analysing `story` as customer or company opinion | Facebook's system text adds noise to the analysis | Use `story` only as a label |
| Storing `created_time` as a plain string | Sorting and date filters break | Parse to a timezone-aware datetime, store as `TIMESTAMPTZ` |
| Using a User token | `/posts` may work but comments fail with code 10 or 200 | Use the Page access token from `/me/accounts` |
| Storing `full_picture` URLs long term | The signed URLs expire | Download the image if it is needed later |

Meta's Page Feed reference states that the API returns about 600 ranked, published posts per year. For a very active Page, "all posts" from the API may be fewer than the posts on the Page, so compare counts once per Page.

## Sources

- [Graph API reference: Page Feed](https://developers.facebook.com/docs/graph-api/reference/page/feed) (pagination example, ~600 posts per year limit)
- [Graph API reference: Page Post](https://developers.facebook.com/docs/graph-api/reference/page-post) (post fields, `parent_id`)
- [Graph API reference: Comment](https://developers.facebook.com/docs/graph-api/reference/comment) (comment fields)