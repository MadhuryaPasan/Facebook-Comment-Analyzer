from backendmini.libs.meta_graph_client import GraphClient
from backendmini.libs.meta_graph_client.client import CommentOrder
from datetime import date, datetime
from typing import Literal

from backendmini.libs.meta_graph_client.models import FBComment, FBCommentPage
from typing import Any


class CommentService:
    """Coordinate comment and reply endpoints with the Meta Graph client."""

    @staticmethod
    def create_reply(client: GraphClient, comment_id: str, message: str) -> dict[str, Any]:
        """Create a reply to the selected comment."""
        return client.create_reply(comment_id, message)

    @staticmethod
    def delete_comment(client: GraphClient, comment_id: str) -> dict[str, Any]:
        """Delete the selected comment or reply."""
        return client.delete_comment(comment_id)

    @staticmethod
    def get_comments_page(client: GraphClient, post_id: str, since: date | datetime | None,
                          until: date | datetime | None,
                          order: CommentOrder, pagination_size: int,
                          after: str | None, get_all: bool, max_results: int | None,
                          include_replies: bool) -> FBCommentPage:
        """Fetch a comments page or all pages for a post."""
        return client.get_comments_page(post_id, since, until, order, pagination_size, None,
                                        after, get_all, max_results, include_replies)

    @staticmethod
    def get_replies_page(client: GraphClient, comment_id: str, since: date | datetime | None,
                         until: date | datetime | None, order: CommentOrder,
                         pagination_size: int, after: str | None,
                         get_all: bool, max_results: int | None) -> FBCommentPage:
        """Fetch a replies page or all pages for a comment."""
        return client.get_replies_page(comment_id, since, until, order, pagination_size, None,
                                       after, get_all, max_results, False)

    @staticmethod
    def get_post_comments(client: GraphClient, post_id: str, max_results: int, include_replies: bool, order: CommentOrder, pagination_size: int) -> list[FBComment]:
        return list(client.get_comments(post_id, max_results, include_replies, order, pagination_size))

    @staticmethod
    def get_replies(client: GraphClient, comment_id: str, max_results: int, order: CommentOrder, pagination_size: int) -> list[FBComment]:
        return list(client.get_replies(comment_id, max_results, order, pagination_size))

    @staticmethod
    def get_threads(client: GraphClient, post_id: str, max_threads: int | None, order: CommentOrder, pagination_size: int) -> list[FBComment]:
        return client.get_comment_threads(post_id, max_threads, order, pagination_size)

    @staticmethod
    def get_comment_threads_with_option(
        client: GraphClient,
        post_id: str,
        include_replies: Literal["none", "flat", "nested"],
        max_threads: int | None,
        order: CommentOrder,
        pagination_size: int,
    ) -> list[FBComment]:
        """Return comments as top-level, flat, or nested comment models."""
        if include_replies == "nested":
            return client.get_comment_threads(post_id, max_threads, order, pagination_size)
        return list(client.get_comments(
            post_id,
            max_results=max_threads if include_replies == "none" else None,
            include_replies=include_replies == "flat",
            order=order,
            pagination_size=pagination_size,
        ))

    @staticmethod
    def get_comment(client: GraphClient, comment_id: str) -> FBComment:
        return client.get_comment_details(comment_id)
