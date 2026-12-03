# Facebook Graph API — Post & Comment Fields

Reference for the Facebook comment-analysis pipeline (fetch all posts and comments from a Page and save them to the database).

> **Key rule:** the Graph API returns only a few default fields. Every other field must be requested explicitly with the `fields=` query parameter.
>
> **Default** column: **Yes** = returned even without a `fields=` parameter · **No** = must be requested in `fields=`.
> Note: as soon as you pass `fields=`, *only* the fields you list are returned — so always include the default ones you need too.
>
> Pin a recent API version in the base URL (the reference docs currently show **v26.0**), e.g. `https://graph.facebook.com/v26.0/`.

---

## 1. Post fields (Page Post node)

Endpoint: `GET /{page-id}/posts` (posts published by the Page) or `GET /{page-id}/feed` (also includes posts by visitors).

| Field | Type | Default | Description |
|---|---|---|---|
| `id` | string | Yes | Post ID, format `{page-id}_{post-id}` |
| `message` | string | Yes (if the post has text) | Text of the post (absent for media-only posts) |
| `created_time` | datetime | Yes | When the post was published |
| `story` | string | Yes (if present) | Auto-generated text, e.g. "X updated their cover photo" |
| `updated_time` | datetime | No | Last time the post or its activity changed — useful for incremental sync |
| `permalink_url` | string | No | Public URL of the post |
| `status_type` | string | No | Kind of post: `added_photos`, `added_video`, `shared_story`, `mobile_status_update`, … |
| `shares` | object `{count}` | No | Number of shares |
| `from` | object `{id, name}` | No | Publisher (the Page for `/posts`; may be visitors for `/feed`) |
| `full_picture` | string | No | URL of the main image |
| `attachments` | object/edge | No | Media, links, albums. Sub-fields: `media_type`, `url`, `title`, `description`, `subattachments` |
| `message_tags` | list | No | Profiles/Pages tagged in the message |
| `is_hidden` | bool | No | Whether the post is hidden |
| `is_published` | bool | No | Published vs scheduled |
| `is_expired` | bool | No | Whether an expiring post has passed its expiry time |
| `scheduled_publish_time` | timestamp | No | Publish time for scheduled posts |
| `place` | object | No | Location tag |
| `child_attachments` | list | No | Items of a multi-link (carousel) post |
| `call_to_action` | object | No | CTA button (ad-type posts) |
| `backdated_time` | datetime | No | Only set if the post was backdated |

### Post edges & aggregated counts

Requested inside `fields` as well — none of these are returned by default.

| Expression | Default | Returns |
|---|---|---|
| `comments.summary(true).limit(0)` | No | Total comment count, without fetching the comments |
| `reactions.summary(total_count).limit(0)` | No | Total reaction count |
| `reactions.type(LOVE).summary(total_count).limit(0).as(love)` | No | Count of one reaction type — repeat with an alias for `LIKE`, `HAHA`, `WOW`, `SAD`, `ANGRY` (useful sentiment signal) |
| `insights` | No | Reach / impressions (needs `read_insights`) |

### Deprecated — do not use

Deprecated for Page posts since **v3.3**: `caption`, `description`, `link`, `name`, `object_id`, `source`, `type`.
Use `attachments` and `status_type` instead.

---

## 2. Comment fields (Comment node)

Endpoint: `GET /{post-id}/comments`

Recommended parameters: `filter=stream` (include replies in one flat list), `order=chronological`, `limit=100`.

| Field | Type | Default | Description |
|---|---|---|---|
| `id` | string | Yes | Comment ID |
| `message` | string | Yes | Comment text — main input for the analyzer |
| `created_time` | datetime | Yes | When the comment was posted |
| `from` | object `{id, name}` | Yes (only when visible) | Commenter — **often missing** for regular users (privacy); store as nullable |
| `parent` | Comment `{id}` | No | Only on replies: the comment being replied to |
| `like_count` | int | No | Number of likes on the comment |
| `comment_count` | int | No | Number of replies to the comment |
| `permalink_url` | string | No | URL of the comment |
| `attachment` | object | No | Photo/sticker/GIF on the comment (singular, unlike posts' `attachments`) |
| `message_tags` | list | No | @mentions in the comment |
| `object` | object | No | The parent object (post/photo) the comment belongs to |
| `is_hidden` | bool | No | Hidden by the Page (often spam/abuse — consider excluding from analysis) |
| `is_private` | bool | No | Whether it is a private comment |
| `can_comment` | bool | No | Whether the viewer can reply |
| `can_hide` / `can_remove` / `can_like` | bool | No | Moderation capabilities of the Page on this comment |
| `can_reply_privately` | bool | No | Whether the Page can send a private reply |
| `user_likes` | bool | No | Whether the viewer (Page) liked the comment |
| `live_broadcast_timestamp` | int | No | For live videos: when in the video the comment was made |
| `private_reply_conversation` | object | No | Messenger conversation started by a private reply, if any |

### Comment edges

| Edge | Default | Returns |
|---|---|---|
| `comments` | No | Replies to this comment |
| `likes` | No | Likes on the comment |
| `reactions` | No | Reactions on the comment |

---

## 3. Recommended field lists for the pipeline

**Posts**

```
fields=id,message,created_time,updated_time,permalink_url,status_type,shares,full_picture,comments.summary(true).limit(0),reactions.summary(total_count).limit(0)
```

**Comments**

```
fields=id,message,created_time,from,parent{id},like_count,comment_count,permalink_url,attachment,is_hidden
&filter=stream&order=chronological&limit=100
```

---

## 4. Notes

- **Defaults can vary** slightly by API version and token type — verify once in the Graph API Explorer by calling the endpoint without `fields=`.
- **Timestamps** arrive as ISO strings like `2026-11-30T14:02:11+0000`. Convert to timezone-aware `datetime` and store as `TIMESTAMPTZ` in PostgreSQL.
- **Pagination** is cursor-based: follow `paging.next` until it is absent.
- **Missing permissions** make a field request return an error rather than silently dropping the field — test each field list once in the Graph API Explorer with the Page access token.
- **Permissions needed** for reading Page posts and comments: `pages_read_engagement`, `pages_read_user_content` (plus `pages_show_list` to obtain the Page token).