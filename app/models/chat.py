
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=20)
    filename: str | None = None
    min_similarity: float = Field(
        default=0.35,
        ge=-1.0,
        le=1.0
    )


class ChatSource(BaseModel):
    chunk_id: str
    filename: str
    page_number: int
    similarity: float
    text: str


class ChatResponse(BaseModel):
    query: str
    answer: str
    total_sources: int
    sources: list[ChatSource]
