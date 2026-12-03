from datetime import UTC, date, datetime, time, timedelta

from sqlmodel import Session

from app.modules.posts.exceptions import PostNotFoundException
from app.modules.posts.models.schemas import (
    PostFilterParams,
    PostListResponseDTO,
    PostResponseDTO,
)
from app.modules.posts.repository import PostRepository


def _start_of_day(day: date) -> datetime:
    return datetime.combine(day, time.min, tzinfo=UTC)


class PostService:
    """Business logic for retrieving Facebook page posts and sentiment overviews."""

    @staticmethod
    def get_posts(filters: PostFilterParams, db: Session) -> PostListResponseDTO:
        """Return posts matching the requested date-range filters."""
        from_dt = _start_of_day(filters.from_date) if filters.from_date else None
        to_dt = _start_of_day(filters.to_date + timedelta(days=1)) if filters.to_date else None
        posts = PostRepository.list_posts(db, from_dt, to_dt)
        return PostListResponseDTO(items=[PostResponseDTO.model_validate(p) for p in posts])

    @staticmethod
    def get_post(post_id: str, db: Session) -> PostResponseDTO:
        """Return a single post and its sentiment breakdown."""
        post = PostRepository.get_by_id(db, post_id)
        if post is None:
            raise PostNotFoundException(post_id)
        # TODO: fill analyzed_count / sentiment_summary once comment analysis is stored
        return PostResponseDTO.model_validate(post)

