
# GraphClientError
# ├── ConfigurationError
# │   └── InvalidPageIDError
# ├── NetworkError
# ├── InvalidResponse
# └── FacebookAPIError
#     ├── InvalidAccessToken
#     │   └── ExpiredAccessToken
#     ├── PermissionDeniedError
#     ├── RateLimitError
#     └── InvalidRequestError

from .models import GraphError


class GraphClientError(Exception):
    """Base class for every error the client raises. Catch this to handle all of them."""


# ---------- Our side: setup / input ----------

class ConfigurationError(GraphClientError):
    """The client is misconfigured or called with invalid input (token, page_id, fields, ...)."""


class InvalidPageIDError(ConfigurationError):
    """The token belongs to a different Page than page_id."""


# ---------- Transport ----------

class NetworkError(GraphClientError):
    """The request never got a response (timeout, DNS failure, connection refused, ...)."""


class InvalidResponse(GraphClientError):
    """A response arrived but is not what the Graph API should return (non-JSON, wrong shape, ...)."""

    def __init__(self, message: str, status_code: int | None = None):
        self.status_code = status_code
        super().__init__(message)


# ---------- Meta's side: errors returned by the Graph API ----------

class FacebookAPIError(GraphClientError):
    """The Graph API returned an {"error": {...}} body."""

    def __init__(self, error: GraphError, status_code: int):
        self.error = error              # the full Pydantic model
        self.status_code = status_code
        super().__init__(f"[{error.code}] {error.message}")


class InvalidAccessToken(FacebookAPIError):      # 190
    pass


class ExpiredAccessToken(InvalidAccessToken):    # 190 / subcode 463
    pass


class PermissionDeniedError(FacebookAPIError):   # 10, 200-299
    pass


class RateLimitError(FacebookAPIError):          # 4, 17, 32, 613
    pass


class InvalidRequestError(FacebookAPIError):     # 100
    pass