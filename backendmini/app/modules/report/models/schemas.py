from pydantic import BaseModel

from backendmini.libs.comment_analyzer.models import CommentReportDTO


class CommentReportResponseDTO(BaseModel):
    data: CommentReportDTO