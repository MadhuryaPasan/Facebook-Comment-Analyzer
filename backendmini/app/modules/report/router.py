from typing import Annotated

from fastapi import APIRouter, Path, status

from backendmini.app.core.dependencies import GraphClientDependency
from backendmini.app.core.exceptions import AppException
from backendmini.app.modules.report.models.schemas import (
    CommentReportResponseDTO,
)
from backendmini.app.modules.report.service import ReportService
from backendmini.libs.comment_analyzer.report import CommentReportError

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get(
    "/posts/{post_id}/commentreport",
    response_model=CommentReportResponseDTO,
    status_code=status.HTTP_200_OK,
    summary="Create a post comment report",
    description=(
        "Fetch all comments and replies for a post, then return the "
        "classification report."
    ),
)
def get_post_comment_report(
    post_id: Annotated[
        str,
        Path(min_length=1, description="Facebook post ID."),
    ],
    client: GraphClientDependency,
) -> CommentReportResponseDTO:
    try:
        report = ReportService.create_post_comment_report(
            client=client,
            post_id=post_id,
        )
        return CommentReportResponseDTO(data=report)
    except CommentReportError as exc:
        raise AppException(
            status_code=502,
            code="COMMENT_REPORT_ERROR",
            detail=str(exc),
        ) from exc
