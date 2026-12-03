from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text, CheckConstraint
from sqlmodel import SQLModel, Field

REACTION_TYPES = ("like", "love", "care", "haha", "wow", "sad", "angry")


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Post(SQLModel, table=True):
    __tablename__ = "posts"
    __table_args__ = (
        # table=True models skip Pydantic validation, so ge=0 must live in the DB
        *(CheckConstraint(f"reaction_{r} >= 0", name=f"ck_posts_reaction_{r}_nonneg")
          for r in REACTION_TYPES),
        CheckConstraint("comment_count >= 0", name="ck_posts_comment_count_nonneg"),
        CheckConstraint("share_count >= 0", name="ck_posts_share_count_nonneg"),
    )

    # FB post ids look like "<page_id>_<post_id>", so use a string PK, not an int
    post_id: str = Field(sa_column=Column(String(64), primary_key=True))

    message: str | None = Field(default=None, sa_column=Column(Text, nullable=True))
    # FB CDN image URLs often exceed 255 chars
    image_url: str | None = Field(default=None, sa_column=Column(Text, nullable=True))

    created_time: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False, index=True)
    )
    is_hidden: bool = Field(default=False)

    # Counts as reported by the Graph API (total_count), not len(fetched comments)
    comment_count: int = Field(default=0)
    share_count: int = Field(default=0)

    reaction_like: int = Field(default=0)
    reaction_love: int = Field(default=0)
    reaction_care: int = Field(default=0)
    reaction_haha: int = Field(default=0)
    reaction_wow: int = Field(default=0)
    reaction_sad: int = Field(default=0)
    reaction_angry: int = Field(default=0)

    # Optional but useful: when this row was last refreshed from the Meta API
    last_synced_at: datetime = Field(
        default_factory=utcnow,
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )

    @property
    def reaction_summary(self) -> dict[str, int]:
        return {r: getattr(self, f"reaction_{r}") for r in REACTION_TYPES}