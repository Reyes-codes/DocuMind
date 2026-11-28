
from pydantic import BaseModel, Field


class Embedding(BaseModel):

    chunk_id: str
    filename: str
    page_number: int
    chunk_index: int

    vector: list[float] = Field(
        min_length=384,
        max_length=384
    )

    dimensions: int = 384
    model_name: str = "intfloat/multilingual-e5-small"

    normalized: bool = True


class EmbeddedDocument(BaseModel):

    filename: str
    total_chunks: int
    embedding_dimensions: int = 384

    model_name: str = "intfloat/multilingual-e5-small"

    embeddings: list[Embedding]

    status: str = "embedded"
