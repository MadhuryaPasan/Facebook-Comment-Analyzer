"""Pydantic models that validate Graph API responses: errors, posts, comments and Page info."""

from datetime import datetime
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field


# ---------- Errors ----------

class GraphError(BaseModel):
    """The `error` object returned by the Graph API."""

    model_config = ConfigDict(extra="allow")  # keep any new error fields Meta adds

    # ---- always present ----
    message: Annotated[str, Field(description="Developer-facing description of the error")]
    type: Annotated[str, Field(description="Error category, e.g. OAuthException, GraphMethodException")]
    code: Annotated[int, Field(description="Main error code: 190 token, 100 bad parameter, 10/200 permission, 4/17/613 rate limit")]
    fbtrace_id: Annotated[str, Field(description="Request ID in Meta's logs, for support/bug reports")]

    # ---- optional (only present when relevant) ----
    error_subcode: Annotated[int | None, Field(description="More specific reason, e.g. 463 expired token, 460 password changed, 33 object not found")] = None
    error_user_title: Annotated[str | None, Field(description="Short title meant for end users")] = None
    error_user_msg: Annotated[str | None, Field(description="Explanation meant for end users")] = None
    is_transient: Annotated[bool | None, Field(description="True if the error is temporary and the request may succeed on retry")] = None
    error_data: Annotated[dict[str, Any] | None, Field(description="Extra details, e.g. which field caused the error")] = None


class GraphErrorResponse(BaseModel):
    """The full error body: {"error": {...}}"""

    error: GraphError


# ---------- Base for data models ----------

class FBModel(BaseModel):
    """Base for every Facebook data model (posts, comments, Page)."""

    model_config = ConfigDict(
        extra="ignore",
        populate_by_name=True,
        frozen=True,
    )


# ---------- Small nested objects ----------

class FBProfile(FBModel):
    """Who made a comment or post (`from`). A person or a Page."""

    id: str
    name: str | None = None


class FBRef(FBModel):
    """A reference to another object by ID, e.g. a comment's `parent`."""

    id: str


class FBShares(FBModel):
    count: int = Field(default=0, ge=0)


class FBCommentsSummary(FBModel):
    total_count: int = Field(default=0, ge=0)
    order: str | None = None
    can_comment: bool | None = None


class FBCommentsEdge(FBModel):
    summary: FBCommentsSummary = FBCommentsSummary()


class FBReactionsSummary(FBModel):
    total_count: int = Field(default=0, ge=0)
    viewer_reaction: str | None = None


class FBReactionsEdge(FBModel):
    summary: FBReactionsSummary = FBReactionsSummary()


# ---------- Post ----------

class FBPost(FBModel):
    """A Page post as returned by /{page-id}/posts or /{post-id}."""

    id: str
    created_time: datetime

    message: str | None = None
    story: str | None = None
    updated_time: datetime | None = None
    permalink_url: str | None = None
    status_type: str | None = None
    full_picture: str | None = None
    parent_id: str | None = None
    author: FBProfile | None = Field(default=None, alias="from")

    shares: FBShares = FBShares()
    comments: FBCommentsEdge = FBCommentsEdge()
    reactions: FBReactionsEdge = FBReactionsEdge()

    # Flat shortcuts so callers don't dig through nested objects
    @property
    def share_count(self) -> int:
        return self.shares.count

    @property
    def comment_count(self) -> int:
        return self.comments.summary.total_count

    @property
    def reaction_count(self) -> int:
        return self.reactions.summary.total_count

    @property
    def text(self) -> str | None:
        """The typed text, or Facebook's generated story if there is none."""
        return self.message or self.story


# ---------- Comment ----------

class FBComment(FBModel):
    """A comment or reply as returned by /{post-id}/comments or /{comment-id}."""

    id: str
    created_time: datetime

    message: str = ""                              # empty for sticker/photo-only comments
    author: FBProfile | None = Field(default=None, alias="from")
    parent: FBRef | None = None                    # set only on replies
    like_count: int = Field(default=0, ge=0)
    comment_count: int = Field(default=0, ge=0)    # number of replies
    permalink_url: str | None = None
    is_hidden: bool = False

    @property
    def parent_id(self) -> str | None:
        return self.parent.id if self.parent else None

    @property
    def is_reply(self) -> bool:
        return self.parent is not None


# ---------- Page ----------

class FBPage(FBModel):
    """Page info as returned by /{page-id}."""

    id: str
    name: str
    about: str | None = None
    category: str | None = None
    fan_count: int | None = None
    followers_count: int | None = None
    link: str | None = None

# ---------- Comment thread ----------

class FBCommentThread(FBModel):
    """
    A comment with its replies, nested to any depth:

        comment
        └── replies: [FBCommentThread, ...]
                     └── replies: [FBCommentThread, ...]
    """

    comment: FBComment
    replies: list["FBCommentThread"] = []

    @property
    def reply_count(self) -> int:
        """Direct replies only."""
        return len(self.replies)

    @property
    def total_reply_count(self) -> int:
        """All replies at every depth below this comment."""
        return sum(1 + r.total_reply_count for r in self.replies)

    @property
    def depth(self) -> int:
        """How many levels of replies sit below this comment (0 = no replies)."""
        return 1 + max((r.depth for r in self.replies), default=-1)


FBCommentThread.model_rebuild()   # resolve the self-reference "FBCommentThread"