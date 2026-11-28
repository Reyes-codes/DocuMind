from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Request
)

from app.config import settings
from app.models.document import ProcessedDocument
from app.models.chunk import ChunkedDocument
from app.models.vector_search import IndexingResponse

from app.security.file_validation import (
    validate_pdf,
    PDFValidationError
)

from app.services.pdf_processor import extract_pdf
from app.services.chunker import chunk_document
from app.services.embedding_service import embed_chunks


router = APIRouter()


async def process_uploaded_pdf(
    file: UploadFile
) -> ProcessedDocument:

    try:

        filename = file.filename or ""

        max_size = settings.max_file_size_mb * 1024 * 1024

        content = await file.read(max_size + 1)

        validate_pdf(
            filename,
            file.content_type,
            content
        )

        return extract_pdf(filename, content)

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


@router.post(
    "/documents/index",
    response_model=IndexingResponse
)
async def index_document(
    request: Request,
    file: UploadFile = File(...)
):

    document = await process_uploaded_pdf(file)

    try:

        chunked = chunk_document(document)

        if not chunked.chunks:
            raise HTTPException(
                status_code=422,
                detail="El PDF no contiene texto indexable."
            )

        embedded = embed_chunks(
            chunks=chunked.chunks,
            filename=chunked.filename
        )

        vector_store = request.app.state.vector_store

        stored = vector_store.upsert_chunks(
            chunks=chunked.chunks,
            embedded_document=embedded
        )

        return IndexingResponse(
            filename=chunked.filename,
            total_chunks=chunked.total_chunks,
            stored_chunks=stored,
            embedding_dimensions=embedded.embedding_dimensions
        )

    except HTTPException:
        raise

    except (OSError, RuntimeError, ValueError) as error:

        raise HTTPException(
            status_code=503,
            detail="No fue posible procesar e indexar el documento."
        ) from error
