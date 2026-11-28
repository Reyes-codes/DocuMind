
from fastapi import APIRouter, Request, HTTPException

from app.models.vector_search import (
    SearchRequest,
    SearchResponse,
    SearchResult
)

from app.services.embedding_service import embed_query


router = APIRouter()


@router.post(
    "/search",
    response_model=SearchResponse
)
def semantic_search(
    payload: SearchRequest,
    request: Request
):

    try:

        query_embedding = embed_query(payload.query)

        vector_store = request.app.state.vector_store

        results = vector_store.search(
            query_embedding=query_embedding,
            top_k=payload.top_k,
            filename=payload.filename,
            min_similarity=payload.min_similarity
        )

        return SearchResponse(
            query=payload.query,
            total_results=len(results),
            results=[
                SearchResult(**result)
                for result in results
            ]
        )

    except (OSError, RuntimeError, ValueError) as error:

        raise HTTPException(
            status_code=503,
            detail="No fue posible realizar la búsqueda semántica."
        ) from error
