from backendmini.app.core.config import Config
from backendmini.app.main import app

__all__ = ["app"]


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backendmini.app.main:app",
        host=Config.BACKEND_HOST,
        port=Config.BACKEND_PORT,
        reload=Config.BACKEND_DEBUG,
        log_level="info",
    )
