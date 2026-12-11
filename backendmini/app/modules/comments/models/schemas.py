from backendmini.app.shared.schemas import ItemListDTO
from backendmini.libs.meta_graph_client.models import FBComment, FBCommentPage


class CommentListResponseDTO(ItemListDTO[FBComment]):
    """Comment collection; FBComment.replies carries nested child replies."""

    pass


class CommentPageResponseDTO(FBCommentPage):
    """One page of comments or replies, with Meta load-more cursor metadata."""

    pass
