from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.shared.dtos import DateRangeParams
from app.shared.types import FBPostId


class PostFilterParams(DateRangeParams):
    """Query parameters for filtering the posts list (`GET /posts`)."""


class SentimentSummaryDTO(BaseModel):
    """Aggregated sentiment counts for analyzed comments on a post."""

    positive: Annotated[int, Field(ge=0, description="Number of positive comments")] = 0
    neutral: Annotated[int, Field(ge=0, description="Number of neutral comments")] = 0
    negative: Annotated[int, Field(ge=0, description="Number of negative comments")] = 0

class ReactionSummaryDTO(BaseModel):
    """Reaction counts for post."""
    like: Annotated[int, Field(ge=0, description="Number of like reaction")] = 0
    love: Annotated[int, Field(ge=0, description="Number of love reaction")] = 0
    care : Annotated[int, Field(ge=0, description="Number of care reaction")] = 0
    haha: Annotated[int, Field(ge=0, description="Number of haha reaction")] = 0
    wow: Annotated[int, Field(ge=0, description="Number of wow reaction")] = 0
    sad: Annotated[int, Field(ge=0, description="Number of sad reaction")] = 0
    angry: Annotated[int, Field(ge=0, description="Number of angry reaction")] = 0


class PostResponseDTO(BaseModel):
    """Serialized Facebook post with comment and sentiment counts."""

    model_config = ConfigDict(from_attributes=True)

    post_id: FBPostId
    message: Annotated[str | None, Field(description="Post caption/body text, if any")] = None
    image_url: Annotated[str | None, Field(description="Image URL for post")] = None
    created_time: Annotated[datetime, Field(description="UTC timestamp when the post was published")]
    is_hidden: Annotated[bool, Field(description="Is this post hidden?")] = False
    comment_count: Annotated[int, Field(ge=0, description="Total comments on the post")]
    share_count: Annotated[int, Field(ge=0, description="Number of shared comments on the post")]
    analyzed_count: Annotated[int, Field(ge=0, description="Comments that already have an analysis")] = 0
    reaction_summary: Annotated[ReactionSummaryDTO, Field(description="Reaction counts")]
    sentiment_summary: Annotated[SentimentSummaryDTO, Field(default_factory=SentimentSummaryDTO)]


class PostListResponseDTO(BaseModel):
    """Response envelope containing a list of Facebook posts."""

    items: Annotated[list[PostResponseDTO], Field(description="Matching Facebook posts")]
