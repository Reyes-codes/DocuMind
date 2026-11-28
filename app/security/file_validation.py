from app.config import settings


class PDFValidationError(ValueError):

    def __init__(self, message: str, status_code: int = 422):
        super().__init__(message)
        self.status_code = status_code


def validate_pdf(
    filename: str,
    content_type: str | None,
    content: bytes
):

    if not filename.lower().endswith(".pdf"):
        raise PDFValidationError(
            "Solo se permiten archivos PDF.", 415
        )

    if content_type not in (
        "application/pdf",
        "application/octet-stream"
    ):
        raise PDFValidationError(
            "Tipo de archivo no permitido.", 415
        )

    if not content:
        raise PDFValidationError(
            "El archivo está vacío."
        )

    max_size = settings.max_file_size_mb * 1024 * 1024

    if len(content) > max_size:
        raise PDFValidationError(
            f"El archivo supera los "
            f"{settings.max_file_size_mb} MB permitidos.",
            413
        )

    if not content.startswith(b"%PDF-"):
        raise PDFValidationError(
            "El archivo no tiene una firma PDF válida."
        )