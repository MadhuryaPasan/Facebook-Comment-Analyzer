import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from backendmini.app.core.exceptions import (
    AppException,
    ConfigurationError,
    ExpiredAccessToken,
    FacebookAPIError,
    GraphClientError,
    InvalidAccessToken,
    InvalidPageIDError,
    InvalidRequestError,
    InvalidResponse,
    NetworkError,
    PermissionDeniedError,
    RateLimitError,
)

logger = logging.getLogger(__name__)


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"error": {"code": exc.code, "message": exc.detail}})


async def graph_exception_handler(request: Request, exc: GraphClientError) -> JSONResponse:
    if isinstance(exc, ExpiredAccessToken):
        status, code = 401, "META_TOKEN_EXPIRED"
    elif isinstance(exc, InvalidAccessToken):
        status, code = 401, "META_TOKEN_INVALID"
    elif isinstance(exc, (PermissionDeniedError, InvalidPageIDError)):
        status, code = 403, "META_PERMISSION_DENIED"
    elif isinstance(exc, RateLimitError):
        status, code = 429, "META_RATE_LIMIT"
    elif isinstance(exc, InvalidRequestError | ConfigurationError):
        status, code = 400, "META_BAD_REQUEST"
    elif isinstance(exc, NetworkError):
        status, code = 504, "META_NETWORK_ERROR"
    elif isinstance(exc, InvalidResponse):
        status, code = 502, "META_INVALID_RESPONSE"
    elif isinstance(exc, FacebookAPIError):
        status, code = (exc.status_code if exc.status_code in (400, 404, 429) else 502), "META_API_ERROR"
    else:
        status, code = 502, "META_CLIENT_ERROR"

    if isinstance(exc, FacebookAPIError):
        logger.warning("Meta API error [%s]: %s", exc.error.code, exc.error.message)
        detail = {"code": code, "message": exc.error.error_user_msg or exc.error.message,
                  "meta_code": exc.error.code, "fbtrace_id": exc.error.fbtrace_id}
    else:
        logger.warning("Meta Graph client error: %s", exc)
        detail = {"code": code, "message": str(exc)}
    return JSONResponse(status_code=status, content={"error": detail})


async def unexpected_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled backendmini request failure", exc_info=exc)
    return JSONResponse(status_code=500, content={"error": {"code": "INTERNAL_ERROR", "message": "An unexpected server error occurred."}})


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppException, app_exception_handler)
    app.add_exception_handler(GraphClientError, graph_exception_handler)
    app.add_exception_handler(Exception, unexpected_exception_handler)
