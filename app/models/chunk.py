from pydantic import BaseModel


class Chunk(BaseModel):

    chunk_id: str
    filename: str
    page_number: int
    chunk_index: int

    text: str
    token_count: int

    token_start: int
    token_end: int

    char_start: int
    char_end: int


class ChunkedDocument(BaseModel):

    filename: str
    page_count: int
    total_chunks: int

    chunk_size: int
    chunk_overlap: int
    tokenizer_model: str

    chunks: list[Chunk]

    status: str = "chunked"