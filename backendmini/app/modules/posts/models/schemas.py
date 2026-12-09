from backendmini.app.shared.schemas import ItemListDTO
from backendmini.libs.meta_graph_client.models import FBPage, FBPost


class PostListResponseDTO(ItemListDTO[FBPost]):
    pass


class PageResponseDTO(FBPage):
    pass
