from collections import Counter
from collections.abc import Mapping, Sequence
from typing import Any


from typesafe_sdk import Choice, TypeSafeClient

from backendmini.libs.meta_graph_client.models import FBComment
from .models import (
    CommentReportDTO,
    IssueCountsDTO,
    NoMessageReportDTO,
    SentimentCountsDTO,
    SpamReportDTO,
    UrgencyCountsDTO,
)


class CommentReportError(Exception):
    """Base exception for comment report errors."""


class InvalidCommentsError(CommentReportError):
    """Raised when the comments input has an invalid structure."""


class CommentClassificationError(CommentReportError):
    """Raised when the model fails to classify a comment."""


class CommentModelConnectionError(CommentReportError):
    """Raised when the model service is unavailable."""


class CommentReport:
    ISSUE_LABELS = (
        "mobile_data",
        "coverage",
        "billing",
        "calls",
        "top_ups",
        "sms",
        "sim_activation",
        "app_access",
        "other",
    )
    SENTIMENT_LABELS = ("positive", "neutral", "negative")
    URGENCY_LABELS = ("routine", "urgent")
    SPAM_LABELS = ("spam", "not_spam")

    def __init__(
        self,
        model: str,
        base_url: str = "http://localhost:11434",
        api_key: str = "ollama",
        timeout: float = 120,
    ) -> None:
        if not isinstance(model, str) or not model.strip():
            raise ValueError("model must be a non-empty string.")
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("base_url must be a non-empty string.")
        if timeout <= 0:
            raise ValueError("timeout must be greater than zero.")

        self.model = model
        self.base_url = base_url
        self.api_key = api_key
        self.timeout = timeout

        # Build the TypeSafe question objects once, then reuse them per comment.
        self._question_schema = self._questions()

    @staticmethod
    def _get_value(comment: Mapping[str, Any] | FBComment, key: str) -> Any:
        if isinstance(comment, Mapping):
            return comment.get(key)
        return getattr(comment, key, None)

    @classmethod
    def _validate_comments(
        cls,
        comments: Sequence[Mapping[str, Any] | FBComment],
    ) -> None:
        if isinstance(comments, (str, bytes)) or not isinstance(comments, Sequence):
            raise InvalidCommentsError(
                "comments must be a list of comment objects."
            )

        for index, comment in enumerate(comments):
            if not isinstance(comment, (Mapping, FBComment)):
                raise InvalidCommentsError(
                    f"comments[{index}] must be a dictionary or FBComment."
                )

            comment_id = cls._get_value(comment, "id")
            message = cls._get_value(comment, "message")

            if not isinstance(comment_id, str) or not comment_id.strip():
                raise InvalidCommentsError(
                    f"comments[{index}] must have a non-empty comment ID."
                )
            if message is not None and not isinstance(message, str):
                raise InvalidCommentsError(
                    f"comments[{index}].message must be a string or None."
                )

    @staticmethod
    def _questions() -> dict[str, Choice]:
        return {
            "issue": Choice(
                instructions=(
                    "Choose the primary telecommunications issue mentioned "
                    "in the comment. If the comment is spam or unrelated, "
                    "choose other."
                ),
                criteria={
                    "mobile_data": (
                        "Mobile internet, 4G/5G speeds, data quota, or home "
                        "broadband/Wi-Fi dropping."
                    ),
                    "coverage": (
                        "No signal, weak signal bars, dead zones, or tower "
                        "outages in an area."
                    ),
                    "billing": (
                        "Unexpected charges, overbilling, invoices, or refund "
                        "requests."
                    ),
                    "calls": (
                        "Dropped calls, inability to make or receive voice "
                        "calls, or poor call audio."
                    ),
                    "top_ups": (
                        "Failed recharges, missing reload balance, or voucher "
                        "and payment issues."
                    ),
                    "sms": (
                        "Delayed or missing text messages, SMS failures, or "
                        "missing banking or app OTPs."
                    ),
                    "sim_activation": (
                        "New SIM/eSIM activation, SIM replacement, or "
                        "registration issues."
                    ),
                    "app_access": (
                        "Cannot access the telecom self-care app, portal, or "
                        "account."
                    ),
                    "other": (
                        "General feedback, plan questions, spam, or anything "
                        "outside the categories above."
                    ),
                },
            ),
            "sentiment": Choice(
                instructions=(
                    "Choose the customer's emotional tone toward the company "
                    "or service."
                ),
                criteria={
                    "positive": "Praise, thanks, satisfaction, or excitement.",
                    "neutral": (
                        "Factual questions, plan inquiries, or statements "
                        "without strong emotion."
                    ),
                    "negative": (
                        "Frustration, complaints, sarcasm, anger, or "
                        "disappointment."
                    ),
                },
            ),
            "urgency": Choice(
                instructions=(
                    "Determine how quickly a support agent needs to respond."
                ),
                criteria={
                    "routine": (
                        "General feedback, minor annoyance, pricing questions, "
                        "or ongoing non-critical issues."
                    ),
                    "urgent": (
                        "Complete service loss, loss of access to essential "
                        "services such as banking OTPs, fraud, or severe work "
                        "or business disruption."
                    ),
                },
            ),
            "spam": Choice(
                instructions=(
                    "Classify whether this is unwanted spam or a genuine "
                    "customer interaction. Support requests, customer "
                    "follow-ups, service issues affecting banking or apps, "
                    "questions, and praise are not spam."
                ),
                criteria={
                    "spam": (
                        "Unsolicited third-party advertisements, scams, fake "
                        "giveaways, crypto/forex promotions, malicious links, "
                        "or unrelated gibberish."
                    ),
                    "not_spam": (
                        "A genuine customer comment, including complaints, "
                        "support follow-ups, service issues, questions, or "
                        "praise. Choose this when unsure."
                    ),
                },
            ),
        }

    def create_report(
        self,
        comments: Sequence[Mapping[str, Any] | FBComment],
    ) -> CommentReportDTO:
        """Classify comments and return summary counts and comment IDs."""
        self._validate_comments(comments)

        issue_counts: Counter[str] = Counter()
        sentiment_counts: Counter[str] = Counter()
        urgency_counts: Counter[str] = Counter()
        spam_comment_ids: list[str] = []
        no_message_ids: list[str] = []
        classified_count = 0

        try:
            with TypeSafeClient(
                timeout=self.timeout,
                api_key=self.api_key,
                base_url=self.base_url,
            ) as client:
                for comment in comments:
                    comment_id = self._get_value(comment, "id")
                    message = (self._get_value(comment, "message") or "").strip()

                    if not message:
                        no_message_ids.append(comment_id)
                        continue

                    try:
                        result = client.system_one(
                            state={"comment": message},
                            questions=self._question_schema,
                            model=self.model,
                        )

                        issue = result.choices["issue"].choice
                        sentiment = result.choices["sentiment"].choice
                        urgency = result.choices["urgency"].choice
                        spam = result.choices["spam"].choice

                        if issue not in self.ISSUE_LABELS:
                            raise ValueError(f"Unexpected issue label: {issue}")
                        if sentiment not in self.SENTIMENT_LABELS:
                            raise ValueError(
                                f"Unexpected sentiment label: {sentiment}"
                            )
                        if urgency not in self.URGENCY_LABELS:
                            raise ValueError(f"Unexpected urgency label: {urgency}")
                        if spam not in self.SPAM_LABELS:
                            raise ValueError(f"Unexpected spam label: {spam}")

                    except Exception as exc:
                        raise CommentClassificationError(
                            f"Could not classify comment {comment_id}."
                        ) from exc

                    if spam == "spam":
                        spam_comment_ids.append(comment_id)
                        continue

                    issue_counts[issue] += 1
                    sentiment_counts[sentiment] += 1
                    urgency_counts[urgency] += 1
                    classified_count += 1

        except (InvalidCommentsError, CommentClassificationError):
            raise
        except Exception as exc:
            raise CommentModelConnectionError(
                "Could not connect to the TypeSafe-compatible model service."
            ) from exc

        return CommentReportDTO(
            total_customer_threads=len(comments),
            classified_customer_threads=classified_count,
            issues=IssueCountsDTO(
                **{
                    label: issue_counts[label]
                    for label in self.ISSUE_LABELS
                }
            ),
            sentiment=SentimentCountsDTO(
                **{
                    label: sentiment_counts[label]
                    for label in self.SENTIMENT_LABELS
                }
            ),
            urgency=UrgencyCountsDTO(
                **{
                    label: urgency_counts[label]
                    for label in self.URGENCY_LABELS
                }
            ),
            spam=SpamReportDTO(
                count=len(spam_comment_ids),
                comment_ids=spam_comment_ids,
            ),
            no_message=NoMessageReportDTO(
                count=len(no_message_ids),
                comment_ids=no_message_ids,
            ),
        )