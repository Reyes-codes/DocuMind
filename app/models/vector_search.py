
from pydantic import BaseModel, Field


class IndexingResponse(BaseModel):

    filename: str
    total_chunks: int
    stored_chunks: int
    embedding_dimensions: int = 384
    status: str = "indexed"


class SearchRequest(BaseModel):

    query: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=20)
    filename: str | None = None
    min_similarity: float = Field(
        default=-1.0,
        ge=-1.0,
        le=1.0
    )


class SearchResult(BaseModel):

    chunk_id: str
    text: str
    filename: str
    page_number: int
    chunk_index: int
    distance: float
    similarity: float


class SearchResponse(BaseModel):

    query: str
    total_results: int
    results: list[SearchResult]
