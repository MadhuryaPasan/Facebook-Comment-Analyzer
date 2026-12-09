# Meta Post Fields: Requesting and Returning Data

This note applies to **`backendmini` only**. Its Meta client, response models,
and FastAPI schemas are copies/local code under `backendmini/`. It does not
change the original `backend/` or its database entities. The column notes near
the end are context from the original backend, not instructions to add a
database to `backendmini`.

## Where to configure requested Graph fields

The Graph request is made by the copied client in
`backendmini/libs/meta_graph_client/client.py`. Its `GraphClient.POST_FIELDS`
list is the default field selection used by `get_posts()` and
`get_post_details()`. The client joins that list into the Graph `fields`
parameter and ensures required fields such as `id` and `created_time` are
included.

To make your requested fields the default for post list and detail requests,
update `POST_FIELDS` in that file. The Graph syntax is a comma-separated field
list. Nested edges and aliases (such as `reactions...as(like)`) must be kept as
individual strings; don't split the inner commas into separate top-level
fields. For example:

```python
POST_FIELDS = [
    "id",
    "admin_creator",
    "created_time",
    "full_picture",
    "message",
    "message_tags",
    "shares",
    "is_hidden",
    "permalink_url",
    "attachments{url,media,media_type}",
    "comments.limit(0).summary(true)",
    "reactions.type(LIKE).limit(0).summary(true).as(like)",
    "reactions.type(LOVE).limit(0).summary(true).as(love)",
    "reactions.type(CARE).limit(0).summary(true).as(care)",
    "reactions.type(HAHA).limit(0).summary(true).as(haha)",
    "reactions.type(WOW).limit(0).summary(true).as(wow)",
    "reactions.type(SAD).limit(0).summary(true).as(sad)",
    "reactions.type(ANGRY).limit(0).summary(true).as(angry)",
]
```

The example includes `id` (the API's Graph object ID, distinct from any
database surrogate key) and `permalink_url`, which are useful to return with a
post. The API path is constructed by the client from the configured page ID;
you do not put `1403723142829428/` into `POST_FIELDS`.

## Where to configure response shape

Requesting fields tells Meta what to send. FastAPI's response model determines
what the endpoint validates and includes in its response. The copied models in
`backendmini/libs/meta_graph_client/models.py` define `FBPost` and nested
objects. Add or adjust model fields there to parse and retain requested Graph
data. The module response models in
`backendmini/app/modules/posts/models/schemas.py` wrap the list response and
are the place to change the API envelope or add a dedicated outward-facing
DTO.

The current `FBPost` includes fields such as `id`, `created_time`, `message`,
`full_picture`, `permalink_url`, `shares`, `comments`, and `reactions`. To expose
all of your selection as validated data, extend it with corresponding models
for `admin_creator`, `message_tags`, `attachments`, and the aliased reaction
summary values. Models inherit `FBModel`, whose `extra="ignore"` setting
discards fields that have not been declared. If you instead need to preserve
all unmodelled Graph fields during iteration, change the copied model's extra
policy to `"allow"`; explicit typed models are preferable when the FastAPI
response is intended as a stable contract.

FastAPI endpoints use response models on their decorators. For example, the
posts list route uses `PostListResponseDTO`, which contains `list[FBPost]` in a
`data` property plus a `count`. Its JSON shape is therefore:

```json
{
  "data": [
    {
      "id": "...",
      "created_time": "...",
      "message": "...",
      "full_picture": "..."
    }
  ],
  "count": 1
}
```

Add a field to the nested model to have FastAPI include it in each `data` item.
If you want a different shape (for example a bare array instead of the
`data`/`count` envelope, or flattened attachment/reaction fields), define a
separate Pydantic DTO in `backendmini/app/modules/posts/models/schemas.py`, map
the Graph model to it in `backendmini/app/modules/posts/service.py`, and set
that DTO as the route's `response_model` in
`backendmini/app/modules/posts/router.py`.

## Before and after code example

The current model only describes a subset of the selected Graph response. Since
`FBModel` ignores undeclared fields, adding a field request alone does not make
that field appear in FastAPI's output.

### Before: requested fields and response model

The current client defaults are in `backendmini/libs/meta_graph_client/client.py`:

```python
POST_FIELDS = [
    "id", "message", "story", "created_time", "updated_time",
    "permalink_url", "status_type", "full_picture", "shares",
    "parent_id", "comments.summary(true).limit(0)",
    "reactions.summary(total_count).limit(0)",
]
```

The current `FBPost` model in `backendmini/libs/meta_graph_client/models.py`
only retains its declared attributes:

```python
class FBPost(FBModel):
    id: str
    created_time: datetime
    message: str | None = None
    permalink_url: str | None = None
    full_picture: str | None = None
    shares: FBShares = FBShares()
    comments: FBCommentsEdge = FBCommentsEdge()
    reactions: FBReactionsEdge = FBReactionsEdge()
```

The FastAPI list endpoint already declares its response model in
`backendmini/app/modules/posts/router.py`:

```python
@router.get("", response_model=PostListResponseDTO)
def get_posts(...):
    data = PostService.get_posts(...)
    return PostListResponseDTO(data=data, count=len(data))
```

### After: request and return the additional values

First add the Graph selections to `POST_FIELDS` as individual field strings:

```python
POST_FIELDS = [
    "id",
    "admin_creator",
    "created_time",
    "full_picture",
    "message",
    "message_tags",
    "shares",
    "is_hidden",
    "permalink_url",
    "attachments{url,media,media_type}",
    "comments.limit(0).summary(true)",
    "reactions.type(LIKE).limit(0).summary(true).as(like)",
    "reactions.type(LOVE).limit(0).summary(true).as(love)",
    "reactions.type(CARE).limit(0).summary(true).as(care)",
    "reactions.type(HAHA).limit(0).summary(true).as(haha)",
    "reactions.type(WOW).limit(0).summary(true).as(wow)",
    "reactions.type(SAD).limit(0).summary(true).as(sad)",
    "reactions.type(ANGRY).limit(0).summary(true).as(angry)",
]
```

Then add response models in `backendmini/libs/meta_graph_client/models.py`.
These are a practical starting point; Meta may omit some nested values, so
optional fields and defaults avoid rejecting partial payloads:

```python
class FBAttachmentMedia(FBModel):
    image: dict[str, Any] | None = None
    source: str | None = None


class FBAttachment(FBModel):
    url: str | None = None
    media_type: str | None = None
    media: FBAttachmentMedia | None = None


class FBReactionSummary(FBModel):
    data: list[dict[str, Any]] = []
    summary: FBReactionsSummary = FBReactionsSummary()


class FBPost(FBModel):
    id: str
    created_time: datetime
    admin_creator: FBProfile | None = None
    full_picture: str | None = None
    message: str | None = None
    message_tags: list[dict[str, Any]] | dict[str, Any] | None = None
    is_hidden: bool | None = None
    permalink_url: str | None = None
    attachments: dict[str, Any] | None = None  # Graph edge: {"data": [attachment, ...]}
    shares: FBShares = FBShares()
    comments: FBCommentsEdge = FBCommentsEdge()
    like: FBReactionSummary | None = None
    love: FBReactionSummary | None = None
    care: FBReactionSummary | None = None
    haha: FBReactionSummary | None = None
    wow: FBReactionSummary | None = None
    sad: FBReactionSummary | None = None
    angry: FBReactionSummary | None = None
```

The aliased reaction edge's exact JSON shape should be confirmed against a real
response from the configured Graph API version. If the API returns each alias
as an edge with a `summary`, `FBReactionSummary` exposes its `total_count` as
`post.like.summary.total_count`, and similarly for the other reaction types.
`attachments` above deliberately retains the edge object; for stricter typing,
add a model for its `data` list and use that instead of `dict[str, Any]`.

No special router change is needed if `PostListResponseDTO` continues to wrap
`FBPost`; FastAPI serializes the newly declared fields automatically. The list
response then contains entries like:

```json
{
  "data": [
    {
      "id": "1403723142829428_123456789",
      "created_time": "2026-12-09T10:00:00+0000",
      "admin_creator": {"id": "42", "name": "Page Admin"},
      "full_picture": "https://example.invalid/image.jpg",
      "message": "Example post",
      "message_tags": [],
      "is_hidden": false,
      "permalink_url": "https://www.facebook.com/...",
      "attachments": {"data": [{"url": "https://...", "media_type": "photo"}]},
      "shares": {"count": 12},
      "comments": {"summary": {"total_count": 8}},
      "like": {"summary": {"total_count": 5}},
      "love": {"summary": {"total_count": 2}}
    }
  ],
  "count": 1
}
```

This example is illustrative; exact field availability depends on Meta's API
version, object, permissions, and token. After changing the copied models,
inspect `/docs` or `/openapi.json` to see the updated FastAPI response schema.

## Mapping the requested fields

| Graph API field | Graph response content | Suggested mini API model field |
|---|---|---|
| `id` | Meta post ID | `FBPost.id` |
| `admin_creator` | Creator profile object, commonly ID and name | nested `FBProfile` or a dedicated creator DTO |
| `created_time` | Publication time | `FBPost.created_time` |
| `full_picture` | Post image URL | `FBPost.full_picture` |
| `message` | Post text | `FBPost.message` |
| `message_tags` | Tagged entities and text offsets | typed list/dict field on `FBPost` |
| `shares` | Share summary, including count | `FBPost.shares.count` |
| `is_hidden` | Hidden state when available to the token | `FBPost.is_hidden` |
| `attachments{url,media,media_type}` | Attachment URL, media object, media type | typed attachment/attachment-media DTOs |
| `comments...summary(true)` | Comment edge summary and total | `FBPost.comments.summary.total_count` |
| reaction aliases | Per-type reaction edge summary | typed fields for each alias, or a normalized reaction-count DTO |

Graph's nested `media` value is an object, not necessarily a URL string. It can
include an image source and, depending on attachment type and permissions, a
video source. Model the Graph structure first; a service DTO can then flatten
it to values such as `attachment_image_src` or `attachment_source_url` when
those values are present.

## Original backend field note (context only)

The original backend has a database and its `posts` entity already uses
`post_id` as its primary key, plus `created_time`, `message`, `is_hidden`,
`comment_count`, `share_count`, and reaction count columns (`reaction_like`,
`reaction_love`, `reaction_care`, `reaction_haha`, `reaction_wow`,
`reaction_sad`, `reaction_angry`). The supplied note also proposes potential
original-backend additions: a separate surrogate `id` while keeping `post_id`
unique/indexed, admin creator ID/name, full picture, permalink, flattened
attachment URLs/media type, `raw_payload`, and row timestamps (`created_at`,
`updated_at`). It suggests aligning requested plural count names with the
existing singular columns and retaining the existing reaction naming where
applicable.

Those database columns are **not part of `backendmini`**. This mini service
returns HTTP DTOs and has no database entity or migrations. The table above
explains how to request and return Graph data in the mini API; the original
backend entity changes would be a separate task.
