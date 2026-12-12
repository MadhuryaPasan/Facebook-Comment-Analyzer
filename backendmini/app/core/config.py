import os
from typing import ClassVar

from dotenv import load_dotenv

load_dotenv()


class Config:
    """Configuration for the database-free Meta Graph API service."""

    BACKEND_HOST = os.getenv("BACKEND_HOST", "127.0.0.1")
    BACKEND_PORT = int(os.getenv("BACKEND_PORT", "8001"))
    BACKEND_DEBUG = os.getenv("BACKEND_DEBUG", "false").lower() in ("true", "1", "yes")
    CORS_ORIGINS: ClassVar[list[str]] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
        ).split(",")
        if origin.strip()
    ]
    API_V1_PREFIX = "/api/v1"
    FB_PAGE_ID = os.getenv("FB_PAGE_ID", "")
    FB_PAGE_ACCESS_TOKEN = os.getenv(
        "FB_PAGE_ACCESS_TOKEN", os.getenv("FACEBOOK_ACCESS_TOKEN", "")
    )
    FB_GRAPH_API_VERSION = os.getenv(
        "FB_GRAPH_API_VERSION", os.getenv("GRAPH_API_VERSION", "v27.0")
    )
    FB_GRAPH_API_BASE_URL = f"https://graph.facebook.com/{FB_GRAPH_API_VERSION}"
    FB_PAGINATION_SIZE = int(os.getenv("FB_PAGINATION_SIZE", "100"))
    COMMENT_ANALYZER_MODEL = os.getenv(
        "COMMENT_ANALYZER_MODEL",
        "tev1:0.8b",
    )
    COMMENT_ANALYZER_BASE_URL = os.getenv(
        "COMMENT_ANALYZER_BASE_URL",
        "http://localhost:11434",
    )
    COMMENT_ANALYZER_API_KEY = os.getenv(
        "COMMENT_ANALYZER_API_KEY",
        "ollama",
    )
