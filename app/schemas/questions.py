import uuid

from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    document_id: uuid.UUID | None = None


class SourceResponse(BaseModel):
    document_id: uuid.UUID
    filename: str
    chunk_index: int
    score: float
    text: str


class QuestionResponse(BaseModel):
    answer: str
    sources: list[SourceResponse]