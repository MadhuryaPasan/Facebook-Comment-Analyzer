# Backend Mini

Standalone, database-free FastAPI service organized like the main backend:

```text
backendmini/
├── main.py
├── app/
│   ├── main.py
│   ├── core/          # config, dependencies, logging, error handlers
│   ├── shared/        # response DTOs and Graph data DTO exports
│   ├── api/v1/        # API router registration
│   └── modules/       # posts and comments routers, services, schemas
└── libs/meta_graph_client/  # local copy of the typed Graph client
```

The `meta_graph_client` package is copied from `backend/libs/meta_graph_client`
and locally modified copies can now be maintained here independently. It
includes typed Pydantic models for Graph posts, comments, threads, Page data,
and errors, plus request validation, pagination, and typed client exceptions.

## Configure and run

Copy `.env.example` to `.env` in this folder and set `FB_PAGE_ID` and
`FB_PAGE_ACCESS_TOKEN`. The client validates these credentials against Meta
when the app starts. From the repository root:

```powershell
python -m pip install -r backendmini/requirements.txt
python -m backendmini.main
```

With the existing backend environment, run `uv run python -m backendmini.main`
from `backend/`. The default address is `http://127.0.0.1:8001`; Swagger UI is
at `/docs`.

## API

- `GET /health` and `GET /ready`
- `GET /api/v1/posts/page`
- `GET /api/v1/posts?since=2026-01-01&max_results=100&pagination_size=100`
- `GET /api/v1/posts/{post_id}`
- `GET /api/v1/posts/{post_id}/comments?include_replies=true`
- `GET /api/v1/posts/{post_id}/comment-threads?max_threads=25`
- `GET /api/v1/comments/{comment_id}`
- `GET /api/v1/comments/{comment_id}/replies`

Collection endpoints return `{ "data": [...], "count": n }`. Individual items
use the typed Graph DTOs; edit those response schemas in the module's
`models/schemas.py` or the copied `libs/meta_graph_client/models.py` to shape
what FastAPI returns. Errors share the `{ "error": { "code", "message" } }`
envelope, with Meta's numeric code and `fbtrace_id` included when available.

The original `backend/` and `frontend/` are not modified by this service.
