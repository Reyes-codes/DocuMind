import pymupdf

from app.config import settings
from app.models.document import PageContent, ProcessedDocument
from app.security.file_validation import PDFValidationError


def extract_pdf(
    filename: str,
    content: bytes
) -> ProcessedDocument:

    pages = []
    pages_without_text = []
    total_characters = 0

    try:

        with pymupdf.open(
            stream=content,
            filetype="pdf"
        ) as document:

            if not document.is_pdf:
                raise PDFValidationError(
                    "El documento no es un PDF válido."
                )

            if document.needs_pass:
                raise PDFValidationError(
                    "El PDF está protegido por contraseña."
                )

            page_count = document.page_count

            if page_count > settings.max_pdf_pages:
                raise PDFValidationError(
                    "El documento supera el límite "
                    "de páginas permitido.", 413
                )

            for page in document:

                text = page.get_text(
                    "text",
                    sort=True
                ).strip()

                page_number = page.number + 1

                if not text:
                    pages_without_text.append(page_number)

                character_count = len(text)

                total_characters += character_count

                pages.append(
                    PageContent(
                        page_number=page_number,
                        text=text,
                        character_count=character_count
                    )
                )

            if total_characters == 0:
                raise PDFValidationError(
                    "No se encontró texto extraíble. "
                    "Si el PDF es escaneado, necesita OCR."
                )

    except RuntimeError as error:

        raise PDFValidationError(
            "No fue posible procesar el PDF."
        ) from error

    return ProcessedDocument(
        filename=filename,
        page_count=page_count,
        total_characters=total_characters,
        pages_without_text=pages_without_text,
        pages=pages
    )