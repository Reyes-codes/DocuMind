import pymupdf

from fastapi.testclient import TestClient
from app.main import app
from app.config import settings


client = TestClient(app)


def create_test_pdf(text: str = ""):

    with pymupdf.open() as document:

        page = document.new_page()

        if text:
            page.insert_text((72, 72), text)

        return document.tobytes()


def test_valid_pdf():

    pdf = create_test_pdf(
        "DocuMind procesa documentos PDF."
    )

    response = client.post(
        "/api/documents",
        files={
            "file": (
                "example.pdf",
                pdf,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["page_count"] == 1
    assert data["pages"][0]["page_number"] == 1
    assert "DocuMind" in data["pages"][0]["text"]
    assert data["status"] == "processed"


def test_invalid_extension():

    response = client.post(
        "/api/documents",
        files={
            "file": (
                "example.txt",
                b"Texto de prueba",
                "text/plain"
            )
        }
    )

    assert response.status_code == 415


def test_invalid_pdf():

    response = client.post(
        "/api/documents",
        files={
            "file": (
                "fake.pdf",
                b"Esto no es un PDF",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 422


def test_pdf_without_text():

    pdf = create_test_pdf()

    response = client.post(
        "/api/documents",
        files={
            "file": (
                "empty.pdf",
                pdf,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 422


def test_file_too_large(monkeypatch):

    monkeypatch.setattr(
        settings,
        "max_file_size_mb",
        1
    )

    content = b"%PDF-" + b"0" * (1024 * 1024)

    response = client.post(
        "/api/documents",
        files={
            "file": (
                "large.pdf",
                content,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 413