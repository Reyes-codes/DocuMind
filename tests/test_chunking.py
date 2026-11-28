import pymupdf

from fastapi.testclient import TestClient

from app.main import app
from app.config import settings
from app.models.document import (
    PageContent,
    ProcessedDocument
)
from app.services.chunker import chunk_document
from app.services.tokenizer import (
    count_tokens,
    tokenize_text
)


client = TestClient(app)


def create_document(texts: list[str]):

    pages = []

    for index, text in enumerate(texts, start=1):

        pages.append(
            PageContent(
                page_number=index,
                text=text,
                character_count=len(text)
            )
        )

    return ProcessedDocument(
        filename="test.pdf",
        page_count=len(pages),
        total_characters=sum(len(t) for t in texts),
        pages_without_text=[
            i for i, t in enumerate(texts, start=1)
            if not t.strip()
        ],
        pages=pages
    )


def test_short_page():

    document = create_document([
        "DocuMind procesa documentos."
    ])

    result = chunk_document(document)

    assert result.total_chunks == 1
    assert result.chunks[0].page_number == 1
    assert result.chunks[0].text == document.pages[0].text

    assert result.chunks[0].token_count <= settings.chunk_size


def test_long_page_overlap():

    text = "La inteligencia artificial procesa datos. " * 200

    document = create_document([text])

    result = chunk_document(document)

    assert result.total_chunks > 1

    assert result.chunks[0].token_start == 0

    total_tokens = len(
        tokenize_text(text)["input_ids"]
    )

    assert result.chunks[-1].token_end == total_tokens

    for chunk in result.chunks:

        assert chunk.token_count <= settings.chunk_size

        assert chunk.token_count == count_tokens(chunk.text)

        assert chunk.text == text[
            chunk.char_start:chunk.char_end
        ]

    for previous, current in zip(
        result.chunks,
        result.chunks[1:]
    ):

        assert (
            previous.token_end - current.token_start
            == settings.chunk_overlap
        )


def test_page_boundaries():

    document = create_document([
        "Contenido de la primera pagina.",
        "",
        "Contenido de la tercera pagina."
    ])

    result = chunk_document(document)

    assert result.total_chunks == 2

    assert result.chunks[0].page_number == 1
    assert result.chunks[1].page_number == 3

    assert result.chunks[1].token_start == 0

    assert (
        result.chunks[0].chunk_id
        != result.chunks[1].chunk_id
    )


def test_chunk_endpoint():

    with pymupdf.open() as document:

        page = document.new_page()

        page.insert_text(
            (72, 72),
            "DocuMind genera fragmentos de texto."
        )

        pdf = document.tobytes()

    response = client.post(
        "/api/documents/chunks",
        files={
            "file": (
                "test.pdf",
                pdf,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "chunked"
    assert data["total_chunks"] == 1
    assert data["chunks"][0]["page_number"] == 1


def test_chunk_invalid_pdf():

    response = client.post(
        "/api/documents/chunks",
        files={
            "file": (
                "fake.pdf",
                b"Esto no es un PDF",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 422