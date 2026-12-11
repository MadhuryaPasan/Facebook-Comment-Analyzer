from backendmini.app.shared.schemas import ItemListDTO
from backendmini.libs.meta_graph_client.models import FBPage, FBPost, FBPostPage


# class PostListResponseDTO(ItemListDTO[FBPost]):
#     pass

class PostPageResponseDTO(FBPostPage):
    """Post collection response with Meta load-more cursor metadata."""

    pass


class PageResponseDTO(FBPage):
    pass
