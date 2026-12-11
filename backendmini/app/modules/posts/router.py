from datetime import date
from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from backendmini.app.core.dependencies import GraphClientDependency
from backendmini.app.core.exceptions import FacebookAPIError
from backendmini.app.modules.posts.models.schemas import (
    PageResponseDTO,
    # PostListResponseDTO,
    PostPageResponseDTO,
)
from backendmini.app.modules.posts.service import PostService

router = APIRouter(prefix="/posts", tags=["posts"])


@router.get(
    "",
    response_model=PostPageResponseDTO,
    status_code=status.HTTP_200_OK,
    summary="Fetch Facebook Page posts",
    description=(
        "Fetch one Meta page for load-more, or follow Meta's paging.next links "
        "when get_all=true. The response contains a cursor when another page exists."
    ),
)
def get_posts(
    client: GraphClientDependency,
    since: Annotated[date | None, Query(description="Include posts created on or after this date. Format: YYYY-MM-DD (for example, 2026-12-10).", examples=["2026-12-10"])] = None,
    until: Annotated[date | None, Query(description="Include posts created on or before this date. Format: YYYY-MM-DD (for example, 2026-12-10).", examples=["2026-12-10"])] = None,
    pagination_size: Annotated[int, Query(ge=1, le=100, description="Requested posts per Meta page.")] = 25,
    after: Annotated[str | None, Query(description="Cursor from next_cursor in the previous response.")] = None,
    get_all: Annotated[bool, Query(description="Follow Meta next-page links until exhausted.")] = False,
    max_results: Annotated[int | None, Query(ge=1, le=10000, description="Optional total cap; requires get_all=true.")] = None,
) -> PostPageResponseDTO:
    """Return one page of posts or collect all Meta pages when requested."""
    return PostService.get_all_posts(
        client=client,
        since=since,
        until=until,
        pagination_size=pagination_size,
        after=after,
        get_all=get_all,
        max_results=max_results,
    )


@router.get("/page", response_model=PageResponseDTO, summary="Get Facebook Page information")
def get_page(client: GraphClientDependency) -> PageResponseDTO:
    """Return profile information for the configured Facebook Page."""
    return PostService.get_page(client)


@router.get("/{post_id}")
def get_post(
    post_id: Annotated[str, Path(min_length=1, description="Facebook post ID.")],
    client: GraphClientDependency,
):
    """Return one post by its Meta ID."""
    return PostService.get_post(client, post_id)
