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


# @router.get("", response_model=PostListResponseDTO, status_code=status.HTTP_200_OK)
# def get_posts(
#     client: GraphClientDependency,
#     since: date | None = None,
#     max_results: Annotated[int, Query(ge=1, le=1000)] = 100,
#     pagination_size: Annotated[int, Query(ge=1, le=100)] = 100,
# ) -> PostListResponseDTO:
#     data = PostService.get_posts(client, since, max_results, pagination_size)
#     return PostListResponseDTO(data=data, count=len(data))


@router.get(
    "",
    response_model=PostPageResponseDTO,
    status_code=status.HTTP_200_OK,
)
def get_posts(
    client: GraphClientDependency,
    since: date | None = None,
    pagination_size: Annotated[int, Query(ge=1, le=100)] = 25,
    after: str | None = None,
    get_all: bool = False,
    max_results: Annotated[int | None, Query(ge=1, le=10000)] = None,
) -> PostPageResponseDTO:
    return PostService.get_all_posts(
        client=client,
        since=since,
        pagination_size=pagination_size,
        after=after,
        get_all=get_all,
        max_results=max_results,
    )


@router.get("/page", response_model=PageResponseDTO)
def get_page(client: GraphClientDependency) -> PageResponseDTO:
    return PostService.get_page(client)


@router.get("/{post_id}")
def get_post(
    post_id: Annotated[str, Path(min_length=1)], client: GraphClientDependency
):
    return PostService.get_post(client, post_id)
