from uuid import uuid4

from app.config import settings
from app.models.chunk import Chunk, ChunkedDocument
from app.models.document import ProcessedDocument
from app.services.tokenizer import (
    tokenize_text,
    count_tokens
)


def chunk_document(
    document: ProcessedDocument
) -> ChunkedDocument:

    chunks = []

    chunk_size = settings.chunk_size
    overlap = settings.chunk_overlap

    for page in document.pages:

        text = page.text

        if not text.strip():
            continue

        encoded = tokenize_text(text)

        token_ids = encoded["input_ids"]
        offsets = encoded["offset_mapping"]

        total_tokens = len(token_ids)

        start = 0

        while start < total_tokens:

            end = min(
                start + chunk_size,
                total_tokens
            )

            # Recuperar el texto original del fragmento.
            while end > start:

                char_start = offsets[start][0]
                char_end = offsets[end - 1][1]

                chunk_text = text[char_start:char_end]

                actual_count = count_tokens(chunk_text)

                if actual_count <= chunk_size:
                    break

                end -= 1

            if end <= start:
                raise ValueError(
                    "No fue posible generar un chunk válido."
                )

            if chunk_text.strip():

                chunk = Chunk(
                    chunk_id=str(uuid4()),
                    filename=document.filename,
                    page_number=page.page_number,
                    chunk_index=len(chunks) + 1,
                    text=chunk_text,
                    token_count=actual_count,
                    token_start=start,
                    token_end=end,
                    char_start=char_start,
                    char_end=char_end
                )

                chunks.append(chunk)

            # Finalizar al llegar al último token.
            if end == total_tokens:
                break

            # Avanzar conservando el solapamiento.
            next_start = end - overlap

            if next_start <= start:
                raise ValueError(
                    "El solapamiento impide avanzar."
                )

            start = next_start

    return ChunkedDocument(
        filename=document.filename,
        page_count=document.page_count,
        total_chunks=len(chunks),
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        tokenizer_model=settings.tokenizer_model,
        chunks=chunks
    )