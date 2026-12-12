from backendmini.app.modules.comments.service import CommentService
from backendmini.libs.comment_analyzer.models import CommentReportDTO
from backendmini.libs.comment_analyzer.report import CommentReport
from backendmini.libs.meta_graph_client import GraphClient
from backendmini.app.core.config import Config


class ReportService:
    """Fetch a post's comments and create a report."""

    _comment_reporter = CommentReport(
        model=Config.COMMENT_ANALYZER_MODEL,
        base_url=Config.COMMENT_ANALYZER_BASE_URL,
        api_key=Config.COMMENT_ANALYZER_API_KEY,
    )

    @classmethod
    def create_post_comment_report(
        cls,
        client: GraphClient,
        post_id: str,
    ) -> CommentReportDTO:
        comments = CommentService.get_comment_threads_with_option(
            client=client,
            post_id=post_id,
            include_replies="flat",
            max_threads=None,
            order="chronological",
            pagination_size=None,
        )

        return cls._comment_reporter.create_report(comments)
