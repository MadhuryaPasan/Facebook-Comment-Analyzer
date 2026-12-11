from datetime import date

from backendmini.libs.meta_graph_client import GraphClient
from backendmini.libs.meta_graph_client.models import FBPage, FBPost


class PostService:
    """Coordinate post API requests with the Meta Graph client."""

    @staticmethod
    def get_page(client: GraphClient) -> FBPage:
        """Return information for the configured Facebook Page."""
        return client.get_page_info()

    # @staticmethod
    # def get_posts(client: GraphClient, since: date | None, max_results: int, pagination_size: int):
    #     return list(client.get_posts(since, max_results, pagination_size))

    @staticmethod
    def get_post(client: GraphClient, post_id: str) -> FBPost:
        """Fetch and validate one post by its Meta ID."""
        return client.get_post_details(post_id)

    @staticmethod
    def get_all_posts(
        client: GraphClient,
        since: date | None = None,
        until: date | None = None,
        pagination_size: int | None = None,
        after: str | None = None,
        get_all: bool = False,
        max_results: int | None = None,
    ):
        """Fetch one Meta page of posts or collect pages when get_all is enabled."""
        return client.get_all_posts(
            since=since,
            until=until,
            pagination_size=pagination_size,
            after=after,
            get_all=get_all,
            max_results=max_results,
        )
