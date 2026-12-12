from fastapi import APIRouter

from backendmini.app.modules.comments.router import router as comments_router
from backendmini.app.modules.posts.router import router as posts_router
from backendmini.app.modules.report.router import router as report_router

api_v1_router = APIRouter()
api_v1_router.include_router(posts_router)
api_v1_router.include_router(comments_router)
api_v1_router.include_router(report_router)
