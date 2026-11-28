from fastapi import APIRouter, UploadFile, File, HTTPException

from app.config import settings
from app.models.document import ProcessedDocument
from app.security.file_validation import (
    validate_pdf,
    PDFValidationError
)
from app.services.pdf_processor import extract_pdf


router = APIRouter()


@router.post(
    "/documents",
    response_model=ProcessedDocument
)
async def upload_document(
    file: UploadFile = File(...)
):

    try:

        filename = file.filename or ""

        max_size = (
            settings.max_file_size_mb * 1024 * 1024
        )

        content = await file.read(max_size + 1)

        validate_pdf(
            filename,
            file.content_type,
            content
        )

        processed_document = extract_pdf(
            filename,
            content
        )

        return processed_document

    except PDFValidationError as error:

        raise HTTPException(
            status_code=error.status_code,
            detail=str(error)
        ) from error

    finally:

        await file.close()