from backendmini.app.shared.schemas import ItemListDTO
from backendmini.libs.meta_graph_client.models import FBPage, FBPost, FBPostPage


# class PostListResponseDTO(ItemListDTO[FBPost]):
#     pass

class PostPageResponseDTO(FBPostPage):
    """Response DTO for one page of posts."""

    pass


class PageResponseDTO(FBPage):
    pass
