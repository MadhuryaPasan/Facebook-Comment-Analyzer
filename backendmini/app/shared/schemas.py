from pydantic import BaseModel, Field


class ErrorDetailDTO(BaseModel):
    code: str
    message: str
    meta_code: int | None = None
    fbtrace_id: str | None = None


class ErrorResponseDTO(BaseModel):
    error: ErrorDetailDTO


class ReplyRequestDTO(BaseModel):
    message: str = Field(min_length=1, max_length=8000)


class MutationResponseDTO(BaseModel):
    success: bool = True
    id: str | None = None


class ItemListDTO[T](BaseModel):
    data: list[T]
    count: int
