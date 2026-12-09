import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware

from backendmini.app.api.tags import OPENAPI_TAGS
from backendmini.app.api.v1.router import api_v1_router
from backendmini.app.core.config import Config
from backendmini.app.core.exception_handlers import register_exception_handlers
from backendmini.app.core.logging import setup_logging
from backendmini.libs.meta_graph_client import GraphClient
from backendmini.libs.meta_graph_client.exceptions import GraphClientError

setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.graph_client = None
    if Config.FB_PAGE_ID and Config.FB_PAGE_ACCESS_TOKEN:
        try:
            app.state.graph_client = GraphClient(
                token=Config.FB_PAGE_ACCESS_TOKEN,
                page_id=Config.FB_PAGE_ID,
                base_url=Config.FB_GRAPH_API_BASE_URL,
                pagination_size=Config.FB_PAGINATION_SIZE,
            )
            logger.info("Meta Graph API client initialized for configured Page")
        except GraphClientError as exc:
            logger.error("Meta Graph API client configuration failed: %s", exc)
            app.state.graph_client = exc
    else:
        logger.warning("Set FB_PAGE_ID and FB_PAGE_ACCESS_TOKEN in backendmini/.env")
    yield
    client = app.state.graph_client
    if isinstance(client, GraphClient):
        client.close()


def create_app() -> FastAPI:
    application = FastAPI(
        title="Facebook Comment Analyzer Mini Backend",
        version="0.1.0",
        description="A small, database-free FastAPI wrapper around Meta Graph API.",
        openapi_tags=OPENAPI_TAGS,
        lifespan=lifespan,
    )
    register_exception_handlers(application)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=Config.CORS_ORIGINS,
        allow_credentials=False,
        allow_methods=["GET"],
        allow_headers=["Content-Type", "Authorization"],
    )
    application.include_router(api_v1_router, prefix=Config.API_V1_PREFIX)

    @application.get("/health", status_code=status.HTTP_200_OK, tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.get("/ready", status_code=status.HTTP_200_OK, tags=["health"])
    def ready() -> dict[str, str]:
        if isinstance(application.state.graph_client, GraphClient):
            return {"status": "ready"}
        if isinstance(application.state.graph_client, GraphClientError):
            raise application.state.graph_client
        from fastapi.responses import JSONResponse

        return JSONResponse(status_code=503, content={"error": {"code": "META_NOT_CONFIGURED", "message": "Meta Graph API credentials are not configured."}})

    return application


app = create_app()
