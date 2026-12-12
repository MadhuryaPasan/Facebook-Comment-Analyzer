# Backend Mini

Backend Mini is a small FastAPI service. It sends requests to the Meta Graph API and uses a local Ollama decision model to classify Facebook comments for reports. It does not use a database.

The code is separate from `backend/` and `frontend/`. Changes in this folder do not change those folders.

## Folder structure

```text
backendmini/
├── main.py                         # Starts the FastAPI server
├── app/
│   ├── main.py                     # Creates the FastAPI app
│   ├── core/                       # Settings, dependencies, and error handling
│   ├── shared/                     # Shared DTOs and API schemas
│   ├── api/v1/router.py             # Adds feature routers to /api/v1
│   └── modules/
│       ├── posts/                   # Post routes, service, and response models
│       ├── comments/                # Comment routes, service, and response models
│       └── report/                  # Comment report route, service, and response model
└── libs/
    ├── meta_graph_client/           # Local Meta client and Graph response models
    └── comment_analyzer/            # Decision-model classifier and report models
```

Use `router.py` for HTTP routes. Use `service.py` to connect routes to clients and libraries. Use `libs/meta_graph_client/client.py` for Graph requests and `libs/meta_graph_client/models.py` for Meta response models. Use `libs/comment_analyzer/report.py` to classify comments and build report data.

## Setup

Use Python 3.13. Open PowerShell in the `backendmini` folder.

Sync the project dependencies and create the virtual environment:

```powershell
uv sync --python 3.13
```

Copy `.env.example` to `.env` in `backendmini/`. Set the Page ID and Page token. Keep the comment analyzer settings if you use the report endpoint:

```text
FB_PAGE_ID=your_page_id
FB_PAGE_ACCESS_TOKEN=your_page_access_token
COMMENT_ANALYZER_MODEL=tev1:0.8b
COMMENT_ANALYZER_BASE_URL=http://localhost:11434
COMMENT_ANALYZER_API_KEY=ollama
```

The client checks the token and Page ID at startup. The token must have access to the Page and the requested Graph fields.

### Set up Ollama for comment reports

Install Ollama for Windows from the [Ollama download page](https://ollama.com/download/windows). Tev1 requires Ollama version 0.35 or later. See the [Tev1 model page](https://ollama.com/library/tev1) for model details.

Open PowerShell and download the configured model:

```powershell
ollama --version
ollama pull tev1:0.8b
ollama list
```

Open the Ollama app so its local API is running. The default API address is `http://localhost:11434`, which matches `COMMENT_ANALYZER_BASE_URL` in `.env`. The value `ollama` for `COMMENT_ANALYZER_API_KEY` is a local client placeholder; it is not an Ollama account key.

If you choose a different model, set `COMMENT_ANALYZER_MODEL` to its Ollama model name. The model must support the TypeSafe-compatible `system_one` decision API used by the analyzer.

Start the server from the `backendmini` folder:

```powershell
uv run python main.py
```

The default server address is `http://127.0.0.1:8001`.

## View the API docs

Start the server. Then open one of these addresses in a browser:

- Swagger UI: `http://127.0.0.1:8001/docs`
- ReDoc: `http://127.0.0.1:8001/redoc`
- OpenAPI JSON: `http://127.0.0.1:8001/openapi.json`

The route descriptions and parameter help in Swagger come from the route metadata in each module's `router.py` file.

## Routes

### Health

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Checks that the app is running. |
| `GET` | `/ready` | Checks that the Meta client is ready. |

### Posts

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/v1/posts` | Gets one page of posts or all posts. |
| `GET` | `/api/v1/posts/page` | Gets information about the configured Page. |
| `GET` | `/api/v1/posts/{post_id}` | Gets one post by its ID. |

Example: get one page:

```http
GET /api/v1/posts?pagination_size=25
```

Example response:

```json
{
  "data": [],
  "count": 0,
  "has_more": true,
  "next_cursor": "cursor-from-meta"
}
```

To load more posts, send the returned cursor as `after`:

```http
GET /api/v1/posts?pagination_size=25&after=cursor-from-meta
```

Keep the other filters the same when you use `after`. Meta cursors belong to a specific query and may not work with changed filters.

Example: get all posts:

```http
GET /api/v1/posts?get_all=true&pagination_size=25
```

`get_all=true` follows Meta's `paging.next` links until Meta has no next page. `pagination_size` still sets the requested size of each Meta page. It does not set the total result count. Add `max_results` to cap the total:

```http
GET /api/v1/posts?get_all=true&pagination_size=25&max_results=500
```

When `get_all=true`, the `after` cursor is not used. If `max_results` is omitted, the client collects all posts that Meta makes available. `max_results` must be at least 1.

The post route accepts these query parameters:

| Parameter | Meaning |
|---|---|
| `since` | Include posts on or after this date. |
| `until` | Include posts on or before this date. |
| `pagination_size` | Requested number of posts per Meta page. Range: 1 to 100. Default: 25. |
| `after` | Cursor from `next_cursor` to load the next page. |
| `get_all` | Follow Meta pages when `true`. Default: `false`. |
| `max_results` | Optional total cap. Use only with `get_all=true`. Range: 1 to 10,000. |

Enter dates in `YYYY-MM-DD` format. For example, to select December 11, 2026, set both `since` and `until` to `2026-12-11`. The client sends the date range to Meta in UTC. A date-only `until` includes that full UTC day.

### Comments and replies

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/v1/posts/{post_id}/comments/page` | Gets one page of top-level comments or all matching comments. |
| `GET` | `/api/v1/posts/{post_id}/comment-threads` | Gets comments with no replies, flat replies, or nested replies. |
| `GET` | `/api/v1/comments/{comment_id}` | Gets one comment or reply. |
| `GET` | `/api/v1/comments/{comment_id}/replies/page` | Gets one page of replies or all matching replies. |
| `POST` | `/api/v1/comments/{comment_id}/replies` | Creates a reply. |
| `DELETE` | `/api/v1/comments/{comment_id}` | Deletes a comment or reply. |
| `GET` | `/api/v1/reports/posts/{post_id}/commentreport` | Fetches a post's comments and returns a classification report. |

### Comment report

The report endpoint accepts a post ID. It fetches the post's comments and replies as a flat list, then classifies each returned item with the local Ollama model. It does not accept a request body or date filters.

```http
GET /api/v1/reports/posts/POST_ID/commentreport
```

The response puts the report inside `data`:

```json
{
  "data": {
    "total_customer_threads": 3,
    "classified_customer_threads": 1,
    "issues": {
      "mobile_data": 1,
      "coverage": 0,
      "billing": 0,
      "calls": 0,
      "top_ups": 0,
      "sms": 0,
      "sim_activation": 0,
      "app_access": 0,
      "other": 0
    },
    "sentiment": {
      "positive": 0,
      "neutral": 0,
      "negative": 1
    },
    "urgency": {
      "routine": 0,
      "urgent": 1
    },
    "spam": {
      "count": 1,
      "comment_ids": ["spam_comment_id"]
    },
    "no_message": {
      "count": 1,
      "comment_ids": ["empty_message_comment_id"]
    }
  }
}
```

The values above are examples. `spam.comment_ids` contains IDs classified as spam. `no_message.comment_ids` contains IDs for comments with no text; the model does not classify those comments. Spam and no-text comments are excluded from issue, sentiment, urgency, and `classified_customer_threads` counts.

The current analyzer counts each item in the flat list, including replies, as one entry. Therefore, `total_customer_threads` currently counts comments and replies returned by Meta. The endpoint may take time because it fetches all pages and sends each text item to the local model.

If the report model fails or is unavailable, the endpoint returns a `COMMENT_REPORT_ERROR` response. Meta Graph API errors use the same error handler as the other endpoints.

The comments page and replies page use the same pagination rules as posts. Use `after` with the returned `next_cursor` to load the next page. Use `get_all=true` to follow Meta pages. `max_results` sets an optional total cap when `get_all=true`. Both endpoints accept `since`, `until`, `order`, and `pagination_size`.

Example: get comments for one post:

```http
GET /api/v1/posts/POST_ID/comments/page?pagination_size=25
```

Example: get one page of replies:

```http
GET /api/v1/comments/COMMENT_ID/replies/page?pagination_size=25
```

Use `include_replies` on `/comment-threads` to choose the result format:

| Value | Result |
|---|---|
| `none` | Top-level comments only. |
| `flat` | Comments and replies as separate items. Replies keep their `parent` field. |
| `nested` | Replies appear in each parent's `replies` list. This is the default. |

For example:

```http
GET /api/v1/posts/POST_ID/comment-threads?include_replies=nested
GET /api/v1/posts/POST_ID/comment-threads?include_replies=flat
GET /api/v1/posts/POST_ID/comment-threads?include_replies=none
```

`max_threads` sets the maximum number of top-level comments (threads) to return. It does not count replies.

For example, this request returns up to 10 top-level comments and includes their replies in a nested `replies` list:

```http
GET /api/v1/posts/POST_ID/comment-threads?include_replies=nested&max_threads=10
```

This request returns up to 10 top-level comments without replies:

```http
GET /api/v1/posts/POST_ID/comment-threads?include_replies=none&max_threads=10
```

In `nested` mode, the client fetches replies for each selected top-level comment. This can make extra requests to Meta. If `max_threads` is omitted, the client follows Meta pagination and returns all matching threads. `max_threads` currently has no effect in `flat` mode.

`pagination_size` controls the number of items requested in each Meta page. If omitted, the client uses its configured page size (`FB_PAGINATION_SIZE`) and follows Meta pagination until all matching results are fetched. The accepted range is 1 to 1000. A larger page size requests more items per Meta request; it does not set the total number of threads.

To create a reply, send a JSON body:

```http
POST /api/v1/comments/COMMENT_ID/replies
Content-Type: application/json

{"message": "Thanks for your feedback."}
```

Meta controls which comments the Page token can read, reply to, or delete. The app returns Graph errors in this format:

```json
{
  "error": {
    "code": "META_API_ERROR",
    "message": "Error message from Meta",
    "meta_code": 100,
    "fbtrace_id": "meta-trace-id"
  }
}
```

## Change post or comment fields

The client sends fields from `POST_FIELDS` and `COMMENT_FIELDS` in `libs/meta_graph_client/client.py`. Add a Graph field to the correct list to request it from Meta.

For example, add an attachment field to comments:

```python
COMMENT_FIELDS = [
    "id",
    "message",
    "created_time",
    "attachment",
    # Keep the other current fields here.
]
```

The response model controls which values FastAPI keeps and returns. The same `FBComment` model represents comments and replies. Add comment and reply fields to `FBComment` in `libs/meta_graph_client/models.py`. Add post fields to `FBPost` in the same file.

For nested Graph values, add Pydantic models for the nested structure. Then use those models as field types. For example:

```python
class ExampleMedia(FBModel):
    source: str | None = None


class FBComment(FBModel):
    # Keep the current fields.
    media: ExampleMedia | None = None
```

`FBModel` ignores fields that do not have a declared model field. Therefore, add the field to the model as well as to the Graph field list. The route's response model uses the same DTOs, so FastAPI includes declared fields in its response and schema.

## Add an endpoint

Use the feature module that owns the new endpoint. For a new posts endpoint:

1. Add a method to `app/modules/posts/service.py`.
2. Add the route to `app/modules/posts/router.py`.
3. Add or update a Pydantic response model in `app/modules/posts/models/schemas.py`.
4. Add a client method to `libs/meta_graph_client/client.py` if the Graph call is new.
5. Add or update the Graph model in `libs/meta_graph_client/models.py` if the response has new fields.

Example route:

```python
@router.get(
    "/{post_id}/example",
    response_model=ExampleResponseDTO,
    summary="Get example data",
    description="Gets example data for one post.",
)
def get_post_example(
    post_id: Annotated[str, Path(description="Facebook post ID.")],
    client: GraphClientDependency,
) -> ExampleResponseDTO:
    """Get example data for one post."""
    return PostService.get_example(client, post_id)
```

The posts and comments routers are already included by `app/api/v1/router.py`. Add a new feature router there when you create a new module. Add descriptions to the route and its parameters. These descriptions appear in `/docs`.

## ASD-STE100 note

This README uses short instructions and direct terms. The supplied PDF link could not be read by the available document tool. Check the final text against the ASD-STE100 edition required by your team before you claim full compliance.
