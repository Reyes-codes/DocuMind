from fastapi import APIRouter, UploadFile, File, HTTPException

from app.config import settings
from app.models.document import ProcessedDocument
from app.models.chunk import ChunkedDocument

from app.security.file_validation import (
    validate_pdf,
    PDFValidationError
)

from app.services.pdf_processor import extract_pdf
from app.services.chunker import chunk_document


router = APIRouter()


async def process_uploaded_pdf(
    file: UploadFile
) -> ProcessedDocument:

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

        return extract_pdf(
            filename,
            content
        )

    except PDFValidationError as error:

        raise HTTPException(
            status_code=error.status_code,
            detail=str(error)
        ) from error

    finally:

        await file.close()


@router.post(
    "/documents",
    response_model=ProcessedDocument
)
async def upload_document(
    file: UploadFile = File(...)
):

    return await process_uploaded_pdf(file)


@router.post(
    "/documents/chunks",
    response_model=ChunkedDocument
)
async def upload_and_chunk_document(
    file: UploadFile = File(...)
):

    document = await process_uploaded_pdf(file)

    try:

        return chunk_document(document)

    except OSError as error:

        raise HTTPException(
            status_code=503,
            detail="El tokenizador no está disponible."
        ) from error