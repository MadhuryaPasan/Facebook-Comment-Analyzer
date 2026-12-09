from backendmini.app.shared.schemas import ItemListDTO
from backendmini.libs.meta_graph_client.models import FBComment, FBCommentThread


class CommentListResponseDTO(ItemListDTO[FBComment]):
    pass


class CommentThreadListResponseDTO(ItemListDTO[FBCommentThread]):
    pass
