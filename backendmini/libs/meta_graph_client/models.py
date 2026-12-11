"""Pydantic models that validate Graph API responses: errors, posts, comments and Page info."""

from datetime import datetime
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, AliasPath, model_validator

# ---------- Errors ----------


class GraphError(BaseModel):
    """The `error` object returned by the Graph API."""

    model_config = ConfigDict(extra="allow")  # keep any new error fields Meta adds

    # ---- always present ----
    message: Annotated[
        str, Field(description="Developer-facing description of the error")
    ]
    type: Annotated[
        str,
        Field(description="Error category, e.g. OAuthException, GraphMethodException"),
    ]
    code: Annotated[
        int,
        Field(
            description="Main error code: 190 token, 100 bad parameter, 10/200 permission, 4/17/613 rate limit"
        ),
    ]
    fbtrace_id: Annotated[
        str, Field(description="Request ID in Meta's logs, for support/bug reports")
    ]

    # ---- optional (only present when relevant) ----
    error_subcode: Annotated[
        int | None,
        Field(
            description="More specific reason, e.g. 463 expired token, 460 password changed, 33 object not found"
        ),
    ] = None
    error_user_title: Annotated[
        str | None, Field(description="Short title meant for end users")
    ] = None
    error_user_msg: Annotated[
        str | None, Field(description="Explanation meant for end users")
    ] = None
    is_transient: Annotated[
        bool | None,
        Field(
            description="True if the error is temporary and the request may succeed on retry"
        ),
    ] = None
    error_data: Annotated[
        dict[str, Any] | None,
        Field(description="Extra details, e.g. which field caused the error"),
    ] = None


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


class FBCommentAttachmentTarget(FBModel):
    """Linked Facebook object referenced by a comment attachment."""

    id: str | None = None
    url: str | None = None


class FBCommentAttachment(FBModel):
    """Media or link attached to a Facebook comment or reply."""

    media: "FBAttachmentMedia | None" = None
    target: FBCommentAttachmentTarget | None = None
    title: str | None = None
    type: str | None = None
    url: str | None = None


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


# class FBReactionsEdge(FBModel):
#     summary: FBReactionsSummary = FBReactionsSummary()


# ---------- Post ----------
class FBMediaImage(FBModel):
    src: str
    height: int | None = None
    width: int | None = None


class FBAttachmentMedia(FBModel):
    image: FBMediaImage | None = None
    source: str | None = None


FBCommentAttachment.model_rebuild()


class FBAttachment(FBModel):
    url: str | None = None
    media_type: str | None = None
    media: FBAttachmentMedia | None = None


class FBAttachmentsEdge(FBModel):
    data: list[FBAttachment] = Field(default_factory=list)

class FBPostReactionCount(FBModel):
    like: int = Field(
        default=0, validation_alias=AliasPath("like", "summary", "total_count")
    )
    love: int = Field(
        default=0, validation_alias=AliasPath("love", "summary", "total_count")
    )
    care: int = Field(
        default=0, validation_alias=AliasPath("care", "summary", "total_count")
    )
    haha: int = Field(
        default=0, validation_alias=AliasPath("haha", "summary", "total_count")
    )
    wow: int = Field(
        default=0, validation_alias=AliasPath("wow", "summary", "total_count")
    )
    sad: int = Field(
        default=0, validation_alias=AliasPath("sad", "summary", "total_count")
    )
    angry: int = Field(
        default=0, validation_alias=AliasPath("angry", "summary", "total_count")
    )

    @property
    def total(self) -> int:
        return (
            self.like
            + self.love
            + self.care
            + self.haha
            + self.wow
            + self.sad
            + self.angry
        )


class FBPost(FBModel):
    """A Page post as returned by /{page-id}/posts or /{post-id}."""

    id: str
    created_time: datetime
    permalink_url: str | None = None
    full_picture: str | None = None
    message: str | None = None
    is_hidden: bool | None = None
    admin_creator: FBProfile | None = None
    story: str | None = None

    reactions: FBPostReactionCount = Field(default_factory=FBPostReactionCount)
    shares: FBShares = Field(default_factory=FBShares)
    comments: FBCommentsEdge = Field(default_factory=FBCommentsEdge)
    attachments: FBAttachmentsEdge | None = Field(default_factory=FBAttachmentsEdge)

    @model_validator(mode="before")
    @classmethod
    def _populate_reactions(cls, data: Any) -> Any:
        if isinstance(data, dict) and "reactions" not in data:
            return {**data, "reactions": data}
        return data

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

    @property
    def media_type(self) -> str | None:
        if not self.attachments or not self.attachments.data:
            return None
        return self.attachments.data[0].media_type

    @property
    def source_url(self) -> str | None:
        if not self.attachments or not self.attachments.data:
            return None
        media = self.attachments.data[0].media
        return media.source if media else None


class FBPostPage(BaseModel):
    data: list[FBPost]
    count: int
    has_more: bool = False
    next_cursor: str | None = None


# ---------- Comment ----------


class FBComment(FBModel):
    """A comment or reply as returned by /{post-id}/comments or /{comment-id}."""

    id: str
    created_time: datetime

    message: str = ""  # empty for sticker/photo-only comments
    author: FBProfile | None = Field(default=None, alias="from")
    parent: FBRef | None = None  # set only on replies
    like_count: int = Field(default=0, ge=0)
    comment_count: int = Field(default=0, ge=0)  # number of replies
    permalink_url: str | None = None
    is_hidden: bool = False
    attachment: FBCommentAttachment | None = None
    reactions: "FBCommentReactionCount" = Field(default_factory=lambda: FBCommentReactionCount())
    replies: list["FBComment"] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def _populate_reactions(cls, data: Any) -> Any:
        if isinstance(data, dict) and "reactions" not in data:
            return {**data, "reactions": data}
        return data

    @property
    def parent_id(self) -> str | None:
        return self.parent.id if self.parent else None

    @property
    def is_reply(self) -> bool:
        return self.parent is not None


class FBCommentReactionCount(FBModel):
    like: int = Field(default=0, validation_alias=AliasPath("like", "summary", "total_count"))
    love: int = Field(default=0, validation_alias=AliasPath("love", "summary", "total_count"))
    care: int = Field(default=0, validation_alias=AliasPath("care", "summary", "total_count"))
    haha: int = Field(default=0, validation_alias=AliasPath("haha", "summary", "total_count"))
    wow: int = Field(default=0, validation_alias=AliasPath("wow", "summary", "total_count"))
    sad: int = Field(default=0, validation_alias=AliasPath("sad", "summary", "total_count"))
    angry: int = Field(default=0, validation_alias=AliasPath("angry", "summary", "total_count"))


class FBCommentPage(BaseModel):
    data: list[FBComment]
    count: int
    has_more: bool = False
    next_cursor: str | None = None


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


FBComment.model_rebuild()
