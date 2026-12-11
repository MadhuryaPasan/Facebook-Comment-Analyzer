from typing import Annotated, Literal

from fastapi import APIRouter, Path, Query, status

from backendmini.app.core.dependencies import GraphClientDependency
from datetime import date

from backendmini.app.modules.comments.models.schemas import CommentListResponseDTO, CommentPageResponseDTO
from backendmini.app.shared.schemas import MutationResponseDTO, ReplyRequestDTO
from backendmini.app.modules.comments.service import CommentService
from backendmini.libs.meta_graph_client.client import CommentOrder

router = APIRouter(tags=["comments"])


@router.post(
    "/comments/{comment_id}/replies",
    response_model=MutationResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Create a reply",
    description="Create a Page reply to the specified Facebook comment.",
)
def create_reply(
    comment_id: Annotated[str, Path(min_length=1, description="ID of the comment to reply to.")],
    body: ReplyRequestDTO,
    client: GraphClientDependency,
) -> MutationResponseDTO:
    """Create a reply and return the new Meta comment ID."""
    result = CommentService.create_reply(client, comment_id, body.message)
    return MutationResponseDTO(success=True, id=result.get("id"))


@router.delete(
    "/comments/{comment_id}",
    response_model=MutationResponseDTO,
    summary="Delete a comment or reply",
    description="Delete a comment or reply managed by the configured Page token.",
)
def delete_comment(
    comment_id: Annotated[str, Path(min_length=1, description="ID of the comment or reply to delete.")],
    client: GraphClientDependency,
) -> MutationResponseDTO:
    """Delete a comment or reply and return Meta's success status."""
    result = CommentService.delete_comment(client, comment_id)
    return MutationResponseDTO(success=bool(result.get("success", True)))


@router.get(
    "/posts/{post_id}/comments/page",
    response_model=CommentPageResponseDTO,
    summary="Fetch a page of post comments",
    description="Fetch one Meta page of top-level comments, or follow Meta paging when get_all is true.",
)
def get_post_comments_page(
    post_id: Annotated[str, Path(min_length=1, description="Facebook post ID.")],
    client: GraphClientDependency,
    since: Annotated[date | None, Query(description="Include comments on or after this UTC date. Format: YYYY-MM-DD (for example, 2026-12-10).", examples=["2026-12-10"])] = None,
    until: Annotated[date | None, Query(description="Include comments on or before this UTC date. Format: YYYY-MM-DD (for example, 2026-12-10).", examples=["2026-12-10"])] = None,
    order: Annotated[CommentOrder, Query(description="Preferred order of comments.")] = "chronological",
    pagination_size: Annotated[int, Query(ge=1, le=100, description="Requested comments per Meta page.")] = 100,
    after: Annotated[str | None, Query(description="Cursor from next_cursor in the previous response.")] = None,
    get_all: Annotated[bool, Query(description="Follow Meta next-page links and return all matching comments.")] = False,
    max_results: Annotated[int | None, Query(ge=1, le=10000, description="Optional total cap; requires get_all=true.")] = None,
) -> CommentPageResponseDTO:
    """Return one page for load-more, or all matching comments when requested."""
    return CommentService.get_comments_page(client, post_id, since, until, order, pagination_size,
        after, get_all, max_results, False)


@router.get(
    "/posts/{post_id}/comment-threads",
    response_model=CommentListResponseDTO,
    summary="Fetch post comment threads",
    description="Return top-level comments, comments with flat replies, or nested reply trees.",
)
def get_comment_threads(
    post_id: Annotated[str, Path(min_length=1, description="Facebook post ID.")],
    client: GraphClientDependency,
    include_replies: Annotated[Literal["none", "flat", "nested"], Query(description="none: top-level only; flat: include replies as list items; nested: place replies under each parent.")] = "nested",
    max_threads: Annotated[int | None, Query(ge=1, le=1000, description="Optional cap on top-level comments.")] = None,
    order: Annotated[CommentOrder, Query(description="Preferred order of comments and replies.")] = "chronological",
    pagination_size: Annotated[int | None, Query(ge=1, le=1000, description="Requested items per Meta page. Omit to use the client's configured page size. The client follows Meta pagination and returns all matching threads unless max_threads is set.")] = None,
) -> CommentListResponseDTO:
    """Fetch comment data in top-level, flat, or nested form."""
    data = CommentService.get_comment_threads_with_option(
        client, post_id, include_replies, max_threads, order, pagination_size
    )
    return CommentListResponseDTO(data=data, count=len(data))


@router.get(
    "/comments/{comment_id}/replies/page",
    response_model=CommentPageResponseDTO,
    summary="Fetch a page of replies",
    description="Fetch one Meta page of replies to a comment, or follow Meta paging when get_all is true.",
)
def get_replies_page(
    comment_id: Annotated[str, Path(min_length=1, description="Parent Facebook comment ID.")],
    client: GraphClientDependency,
    since: Annotated[date | None, Query(description="Include replies on or after this UTC date. Format: YYYY-MM-DD (for example, 2026-12-10).", examples=["2026-12-10"])] = None,
    until: Annotated[date | None, Query(description="Include replies on or before this UTC date. Format: YYYY-MM-DD (for example, 2026-12-10).", examples=["2026-12-10"])] = None,
    order: Annotated[CommentOrder, Query(description="Preferred order of replies.")] = "chronological",
    pagination_size: Annotated[int, Query(ge=1, le=100, description="Requested replies per Meta page.")] = 100,
    after: Annotated[str | None, Query(description="Cursor from next_cursor in the previous response.")] = None,
    get_all: Annotated[bool, Query(description="Follow Meta next-page links and return all matching replies.")] = False,
    max_results: Annotated[int | None, Query(ge=1, le=10000, description="Optional total cap; requires get_all=true.")] = None,
) -> CommentPageResponseDTO:
    """Return one reply page for load-more, or all matching replies."""
    return CommentService.get_replies_page(client, comment_id, since, until, order, pagination_size,
        after, get_all, max_results)


@router.get("/comments/{comment_id}")
def get_comment(comment_id: Annotated[str, Path(min_length=1)], client: GraphClientDependency):
    return CommentService.get_comment(client, comment_id)
