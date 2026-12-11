from datetime import date

from backendmini.libs.meta_graph_client import GraphClient
from backendmini.libs.meta_graph_client.models import FBPage, FBPost


class PostService:
    @staticmethod
    def get_page(client: GraphClient) -> FBPage:
        return client.get_page_info()

    # @staticmethod
    # def get_posts(client: GraphClient, since: date | None, max_results: int, pagination_size: int):
    #     return list(client.get_posts(since, max_results, pagination_size))

    @staticmethod
    def get_post(client: GraphClient, post_id: str) -> FBPost:
        return client.get_post_details(post_id)

    @staticmethod
    def get_all_posts(
        client: GraphClient,
        since: date | None = None,
        pagination_size: int | None = None,
        after: str | None = None,
        get_all: bool = False,
        max_results: int | None = None,
    ):
        return client.get_all_posts(
            since=since,
            pagination_size=pagination_size,
            after=after,
            get_all=get_all,
            max_results=max_results,
        )
