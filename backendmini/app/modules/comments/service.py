from backendmini.libs.meta_graph_client import GraphClient
from backendmini.libs.meta_graph_client.client import CommentOrder
from backendmini.libs.meta_graph_client.models import FBComment, FBCommentThread


class CommentService:
    @staticmethod
    def get_post_comments(client: GraphClient, post_id: str, max_results: int, include_replies: bool, order: CommentOrder, pagination_size: int) -> list[FBComment]:
        return list(client.get_comments(post_id, max_results, include_replies, order, pagination_size))

    @staticmethod
    def get_replies(client: GraphClient, comment_id: str, max_results: int, order: CommentOrder, pagination_size: int) -> list[FBComment]:
        return list(client.get_replies(comment_id, max_results, order, pagination_size))

    @staticmethod
    def get_threads(client: GraphClient, post_id: str, max_threads: int | None, order: CommentOrder, pagination_size: int) -> list[FBCommentThread]:
        return client.get_comment_threads(post_id, max_threads, order, pagination_size)

    @staticmethod
    def get_comment(client: GraphClient, comment_id: str) -> FBComment:
        return client.get_comment_details(comment_id)
