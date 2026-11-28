
from functools import lru_cache

import torch
import torch.nn.functional as F
from transformers import AutoModel

from app.config import settings
from app.models.chunk import Chunk
from app.models.embedding import Embedding, EmbeddedDocument
from app.services.tokenizer import get_tokenizer


EMBEDDING_DIMENSIONS = 384
DEFAULT_BATCH_SIZE = 16


@lru_cache(maxsize=1)
def get_embedding_model():

    model = AutoModel.from_pretrained(
        settings.tokenizer_model,
        cache_dir="models_cache"
    )

    model.eval()

    return model


def mean_pooling(
    model_output,
    attention_mask
):

    token_embeddings = model_output.last_hidden_state

    mask = attention_mask.unsqueeze(-1).expand(
        token_embeddings.size()
    ).float()

    summed_embeddings = torch.sum(
        token_embeddings * mask,
        dim=1
    )

    summed_mask = torch.clamp(
        mask.sum(dim=1),
        min=1e-9
    )

    return summed_embeddings / summed_mask


def generate_embeddings(
    texts: list[str],
    prefix: str,
    batch_size: int = DEFAULT_BATCH_SIZE
) -> list[list[float]]:

    if not texts:
        return []

    if prefix not in ("passage:", "query:"):
        raise ValueError("Prefijo de embedding no válido.")

    if batch_size <= 0:
        raise ValueError("El batch_size debe ser positivo.")

    tokenizer = get_tokenizer()
    model = get_embedding_model()

    results = []

    for start in range(0, len(texts), batch_size):

        batch = texts[start:start + batch_size]

        prefixed_texts = [
            f"{prefix} {text}" for text in batch
        ]

        encoded = tokenizer(
            prefixed_texts,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors="pt"
        )

        with torch.inference_mode():

            model_output = model(**encoded)

            embeddings = mean_pooling(
                model_output,
                encoded["attention_mask"]
            )

            embeddings = F.normalize(
                embeddings,
                p=2,
                dim=1
            )

        results.extend(
            embeddings.cpu().tolist()
        )

    return results


def embed_chunks(
    chunks: list[Chunk],
    filename: str,
    batch_size: int = DEFAULT_BATCH_SIZE
) -> EmbeddedDocument:

    if not chunks:
        raise ValueError(
            "No existen chunks para generar embeddings."
        )

    vectors = generate_embeddings(
        texts=[chunk.text for chunk in chunks],
        prefix="passage:",
        batch_size=batch_size
    )

    embeddings = []

    for chunk, vector in zip(chunks, vectors):

        embeddings.append(
            Embedding(
                chunk_id=chunk.chunk_id,
                filename=chunk.filename,
                page_number=chunk.page_number,
                chunk_index=chunk.chunk_index,
                vector=vector
            )
        )

    return EmbeddedDocument(
        filename=filename,
        total_chunks=len(embeddings),
        embedding_dimensions=EMBEDDING_DIMENSIONS,
        embeddings=embeddings
    )


def embed_query(
    query: str
) -> list[float]:

    if not query.strip():
        raise ValueError("La consulta no puede estar vacía.")

    vectors = generate_embeddings(
        texts=[query],
        prefix="query:"
    )

    return vectors[0]
