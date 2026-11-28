
import math
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
import torch

from app.models.chunk import Chunk
from app.services import embedding_service


def create_chunk(
    chunk_id="test-uuid",
    text="DocuMind procesa documentos."
):
    return Chunk(
        chunk_id=chunk_id,
        filename="test.pdf",
        page_number=1,
        chunk_index=1,
        text=text,
        token_count=10,
        token_start=0,
        token_end=10,
        char_start=0,
        char_end=len(text)
    )


def test_mean_pooling():

    token_embeddings = torch.tensor([
        [
            [1.0, 2.0],
            [3.0, 4.0],
            [100.0, 100.0]
        ]
    ])

    attention_mask = torch.tensor([
        [1, 1, 0]
    ])

    model_output = SimpleNamespace(
        last_hidden_state=token_embeddings
    )

    result = embedding_service.mean_pooling(
        model_output,
        attention_mask
    )

    expected = torch.tensor([
        [2.0, 3.0]
    ])

    assert torch.allclose(result, expected)


def test_generate_embeddings_empty_list():

    result = embedding_service.generate_embeddings(
        texts=[],
        prefix="passage:"
    )

    assert result == []


@pytest.mark.parametrize(
    "prefix",
    ["invalid:", "document:", ""]
)
def test_generate_embeddings_invalid_prefix(prefix):

    with pytest.raises(ValueError):
        embedding_service.generate_embeddings(
            texts=["Texto de prueba"],
            prefix=prefix
        )


def test_generate_embeddings_invalid_batch_size():

    with pytest.raises(ValueError):
        embedding_service.generate_embeddings(
            texts=["Texto de prueba"],
            prefix="passage:",
            batch_size=0
        )


def test_generate_embeddings_normalization(monkeypatch):

    fake_tokenizer = MagicMock(
        return_value={
            "input_ids": torch.tensor([[1, 2]]),
            "attention_mask": torch.tensor([[1, 1]])
        }
    )

    fake_model = MagicMock()

    fake_model.return_value = SimpleNamespace(
        last_hidden_state=torch.ones(1, 2, 384)
    )

    monkeypatch.setattr(
        embedding_service,
        "get_tokenizer",
        lambda: fake_tokenizer
    )

    monkeypatch.setattr(
        embedding_service,
        "get_embedding_model",
        lambda: fake_model
    )

    result = embedding_service.generate_embeddings(
        texts=["Texto de prueba"],
        prefix="passage:"
    )

    assert len(result) == 1
    assert len(result[0]) == 384

    norm = math.sqrt(
        sum(value ** 2 for value in result[0])
    )

    assert norm == pytest.approx(1.0, abs=1e-6)


def test_generate_embeddings_batch_processing(monkeypatch):

    fake_tokenizer = MagicMock(
        side_effect=lambda texts, **kwargs: {
            "input_ids": torch.ones(
                len(texts), 2, dtype=torch.long
            ),
            "attention_mask": torch.ones(
                len(texts), 2, dtype=torch.long
            )
        }
    )

    fake_model = MagicMock(
        side_effect=lambda **kwargs: SimpleNamespace(
            last_hidden_state=torch.ones(
                kwargs["input_ids"].shape[0],
                2,
                384
            )
        )
    )

    monkeypatch.setattr(
        embedding_service,
        "get_tokenizer",
        lambda: fake_tokenizer
    )

    monkeypatch.setattr(
        embedding_service,
        "get_embedding_model",
        lambda: fake_model
    )

    texts = [
        "Primer documento",
        "Segundo documento",
        "Tercer documento"
    ]

    result = embedding_service.generate_embeddings(
        texts=texts,
        prefix="passage:",
        batch_size=2
    )

    assert len(result) == 3
    assert fake_model.call_count == 2


def test_embed_chunks_preserves_metadata(monkeypatch):

    chunk = create_chunk()

    vector = [1.0 / math.sqrt(384)] * 384

    monkeypatch.setattr(
        embedding_service,
        "generate_embeddings",
        lambda **kwargs: [vector]
    )

    result = embedding_service.embed_chunks(
        chunks=[chunk],
        filename="test.pdf"
    )

    assert result.total_chunks == 1
    assert result.filename == "test.pdf"

    embedding = result.embeddings[0]

    assert embedding.chunk_id == chunk.chunk_id
    assert embedding.filename == chunk.filename
    assert embedding.page_number == chunk.page_number
    assert embedding.chunk_index == chunk.chunk_index
    assert len(embedding.vector) == 384


def test_embed_chunks_empty_list():

    with pytest.raises(ValueError):
        embedding_service.embed_chunks(
            chunks=[],
            filename="test.pdf"
        )


def test_embed_query_empty_string():

    with pytest.raises(ValueError):
        embedding_service.embed_query("   ")


def test_embed_query_returns_vector(monkeypatch):

    vector = [1.0 / math.sqrt(384)] * 384

    def fake_generate_embeddings(**kwargs):

        assert kwargs["prefix"] == "query:"

        return [vector]

    monkeypatch.setattr(
        embedding_service,
        "generate_embeddings",
        fake_generate_embeddings
    )

    result = embedding_service.embed_query(
        "¿Qué es inteligencia artificial?"
    )

    assert len(result) == 384
