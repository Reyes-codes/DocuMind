import math
import pytest

from app.models.chunk import Chunk
from app.models.embedding import Embedding, EmbeddedDocument
from app.services.vector_store import VectorStore


def create_chunk(chunk_id, filename, text, index):

    return Chunk(
        chunk_id=chunk_id,
        filename=filename,
        page_number=1,
        chunk_index=index,
        text=text,
        token_count=10,
        token_start=0,
        token_end=10,
        char_start=0,
        char_end=len(text)
    )


def create_embedding(chunk, vector):

    return Embedding(
        chunk_id=chunk.chunk_id,
        filename=chunk.filename,
        page_number=chunk.page_number,
        chunk_index=chunk.chunk_index,
        vector=vector
    )


def test_upsert_and_count(tmp_path):

    store = VectorStore(
        str(tmp_path / "chroma"),
        "test_collection"
    )

    chunk = create_chunk(
        "chunk-1",
        "test.pdf",
        "DocuMind utiliza inteligencia artificial.",
        1
    )

    vector = [1.0] + [0.0] * 383

    embedded = EmbeddedDocument(
        filename="test.pdf",
        total_chunks=1,
        embeddings=[create_embedding(chunk, vector)]
    )

    stored = store.upsert_chunks([chunk], embedded)

    assert stored == 1
    assert store.count() == 1


def test_semantic_search_returns_text_and_metadata(tmp_path):

    store = VectorStore(
        str(tmp_path / "chroma"),
        "search_collection"
    )

    chunk1 = create_chunk(
        "chunk-1",
        "first.pdf",
        "Inteligencia artificial y aprendizaje automático.",
        1
    )

    chunk2 = create_chunk(
        "chunk-2",
        "second.pdf",
        "La cocina mexicana tiene una gran variedad.",
        1
    )

    vector1 = [1.0] + [0.0] * 383
    vector2 = [0.0, 1.0] + [0.0] * 382

    embedded = EmbeddedDocument(
        filename="test.pdf",
        total_chunks=2,
        embeddings=[
            create_embedding(chunk1, vector1),
            create_embedding(chunk2, vector2)
        ]
    )

    store.upsert_chunks(
        [chunk1, chunk2],
        embedded
    )

    results = store.search(
        query_embedding=vector1,
        top_k=2
    )

    assert len(results) == 2
    assert results[0]["chunk_id"] == "chunk-1"
    assert results[0]["filename"] == "first.pdf"
    assert results[0]["text"] == chunk1.text


def test_search_filters_by_filename(tmp_path):

    store = VectorStore(
        str(tmp_path / "chroma"),
        "filter_collection"
    )

    chunk1 = create_chunk(
        "chunk-1",
        "first.pdf",
        "Primer documento.",
        1
    )

    chunk2 = create_chunk(
        "chunk-2",
        "second.pdf",
        "Segundo documento.",
        1
    )

    vector = [1.0] + [0.0] * 383

    embedded = EmbeddedDocument(
        filename="test.pdf",
        total_chunks=2,
        embeddings=[
            create_embedding(chunk1, vector),
            create_embedding(chunk2, vector)
        ]
    )

    store.upsert_chunks([chunk1, chunk2], embedded)

    results = store.search(
        query_embedding=vector,
        top_k=5,
        filename="second.pdf"
    )

    assert len(results) == 1
    assert results[0]["filename"] == "second.pdf"


def test_data_persists_after_reopening(tmp_path):

    path = str(tmp_path / "persistent_chroma")

    store1 = VectorStore(path, "persistent_collection")

    chunk = create_chunk(
        "persistent-1",
        "test.pdf",
        "Este fragmento debe permanecer almacenado.",
        1
    )

    vector = [1.0 / math.sqrt(384)] * 384

    embedded = EmbeddedDocument(
        filename="test.pdf",
        total_chunks=1,
        embeddings=[create_embedding(chunk, vector)]
    )

    store1.upsert_chunks([chunk], embedded)

    store2 = VectorStore(path, "persistent_collection")

    assert store2.count() == 1

    results = store2.search(
        query_embedding=vector,
        top_k=1
    )

    assert results[0]["chunk_id"] == "persistent-1"


def test_search_empty_collection_returns_empty_list(tmp_path):

    store = VectorStore(
        str(tmp_path / "empty_chroma"),
        "empty_collection"
    )

    vector = [1.0] + [0.0] * 383

    assert store.search(vector) == []

def test_search_returns_similarity_score(tmp_path):

    store = VectorStore(
        str(tmp_path / "similarity_chroma"),
        "similarity_collection"
    )

    chunk = create_chunk(
        "similarity-1",
        "test.pdf",
        "Inteligencia artificial.",
        1
    )

    vector = [1.0] + [0.0] * 383

    embedded = EmbeddedDocument(
        filename="test.pdf",
        total_chunks=1,
        embeddings=[create_embedding(chunk, vector)]
    )

    store.upsert_chunks([chunk], embedded)

    results = store.search(
        query_embedding=vector,
        top_k=1
    )

    assert len(results) == 1
    assert results[0]["similarity"] == pytest.approx(1.0)
    assert results[0]["distance"] == pytest.approx(0.0)


def test_search_filters_by_minimum_similarity(tmp_path):

    store = VectorStore(
        str(tmp_path / "threshold_chroma"),
        "threshold_collection"
    )

    chunk1 = create_chunk(
        "relevant-1",
        "test.pdf",
        "Fragmento relevante.",
        1
    )

    chunk2 = create_chunk(
        "irrelevant-1",
        "test.pdf",
        "Fragmento diferente.",
        2
    )

    vector1 = [1.0] + [0.0] * 383
    vector2 = [0.0, 1.0] + [0.0] * 382

    embedded = EmbeddedDocument(
        filename="test.pdf",
        total_chunks=2,
        embeddings=[
            create_embedding(chunk1, vector1),
            create_embedding(chunk2, vector2)
        ]
    )

    store.upsert_chunks([chunk1, chunk2], embedded)

    results = store.search(
        query_embedding=vector1,
        top_k=2,
        min_similarity=0.6
    )

    assert len(results) == 1
    assert results[0]["chunk_id"] == "relevant-1"
    assert results[0]["similarity"] >= 0.6


def test_search_default_threshold_preserves_results(tmp_path):

    store = VectorStore(
        str(tmp_path / "default_threshold_chroma"),
        "default_threshold_collection"
    )

    chunk = create_chunk(
        "default-1",
        "test.pdf",
        "Fragmento de prueba.",
        1
    )

    vector = [1.0] + [0.0] * 383

    embedded = EmbeddedDocument(
        filename="test.pdf",
        total_chunks=1,
        embeddings=[create_embedding(chunk, vector)]
    )

    store.upsert_chunks([chunk], embedded)

    results = store.search(
        query_embedding=vector,
        top_k=5
    )

    assert len(results) == 1


def test_search_rejects_invalid_similarity_threshold(tmp_path):

    store = VectorStore(
        str(tmp_path / "invalid_threshold_chroma"),
        "invalid_threshold_collection"
    )

    vector = [1.0] + [0.0] * 383

    import pytest

    with pytest.raises(ValueError):
        store.search(
            query_embedding=vector,
            min_similarity=1.5
        )


def test_search_rejects_non_finite_embeddings(tmp_path):

    store = VectorStore(
        str(tmp_path / "invalid_embedding_chroma"),
        "invalid_embedding_collection"
    )

    vector = [1.0] + [0.0] * 383
    vector[0] = float("nan")

    import pytest

    with pytest.raises(ValueError):
        store.search(query_embedding=vector)
