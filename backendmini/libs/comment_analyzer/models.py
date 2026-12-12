from pydantic import BaseModel, Field


class IssueCountsDTO(BaseModel):
    mobile_data: int = Field(ge=0)
    coverage: int = Field(ge=0)
    billing: int = Field(ge=0)
    calls: int = Field(ge=0)
    top_ups: int = Field(ge=0)
    sms: int = Field(ge=0)
    sim_activation: int = Field(ge=0)
    app_access: int = Field(ge=0)
    other: int = Field(ge=0)


class SentimentCountsDTO(BaseModel):
    positive: int = Field(ge=0)
    neutral: int = Field(ge=0)
    negative: int = Field(ge=0)


class UrgencyCountsDTO(BaseModel):
    routine: int = Field(ge=0)
    urgent: int = Field(ge=0)


class SpamReportDTO(BaseModel):
    count: int = Field(ge=0)
    comment_ids: list[str]


class NoMessageReportDTO(BaseModel):
    count: int = Field(ge=0)
    comment_ids: list[str]


class CommentReportDTO(BaseModel):
    total_customer_threads: int = Field(ge=0)
    classified_customer_threads: int = Field(ge=0)
    issues: IssueCountsDTO
    sentiment: SentimentCountsDTO
    urgency: UrgencyCountsDTO
    spam: SpamReportDTO
    no_message: NoMessageReportDTO