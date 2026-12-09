from typing import Annotated

from fastapi import APIRouter, Path, Query

from backendmini.app.core.dependencies import GraphClientDependency
from backendmini.app.modules.comments.models.schemas import CommentListResponseDTO, CommentThreadListResponseDTO
from backendmini.app.modules.comments.service import CommentService
from backendmini.libs.meta_graph_client.client import CommentOrder

router = APIRouter(tags=["comments"])


@router.get("/posts/{post_id}/comments", response_model=CommentListResponseDTO)
def get_post_comments(
    post_id: Annotated[str, Path(min_length=1)], client: GraphClientDependency,
    max_results: Annotated[int, Query(ge=1, le=1000)] = 100,
    include_replies: bool = True,
    order: CommentOrder = "chronological",
    pagination_size: Annotated[int, Query(ge=1, le=100)] = 100,
) -> CommentListResponseDTO:
    data = CommentService.get_post_comments(client, post_id, max_results, include_replies, order, pagination_size)
    return CommentListResponseDTO(data=data, count=len(data))


@router.get("/posts/{post_id}/comment-threads", response_model=CommentThreadListResponseDTO)
def get_comment_threads(
    post_id: Annotated[str, Path(min_length=1)], client: GraphClientDependency,
    max_threads: Annotated[int | None, Query(ge=1, le=1000)] = None,
    order: CommentOrder = "chronological",
    pagination_size: Annotated[int, Query(ge=1, le=100)] = 100,
) -> CommentThreadListResponseDTO:
    data = CommentService.get_threads(client, post_id, max_threads, order, pagination_size)
    return CommentThreadListResponseDTO(data=data, count=len(data))


@router.get("/comments/{comment_id}/replies", response_model=CommentListResponseDTO)
def get_replies(
    comment_id: Annotated[str, Path(min_length=1)], client: GraphClientDependency,
    max_results: Annotated[int, Query(ge=1, le=1000)] = 100,
    order: CommentOrder = "chronological",
    pagination_size: Annotated[int, Query(ge=1, le=100)] = 100,
) -> CommentListResponseDTO:
    data = CommentService.get_replies(client, comment_id, max_results, order, pagination_size)
    return CommentListResponseDTO(data=data, count=len(data))


@router.get("/comments/{comment_id}")
def get_comment(comment_id: Annotated[str, Path(min_length=1)], client: GraphClientDependency):
    return CommentService.get_comment(client, comment_id)
