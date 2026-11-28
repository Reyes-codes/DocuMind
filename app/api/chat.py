
from fastapi import APIRouter, HTTPException, Request

from app.models.chat import ChatRequest, ChatResponse
from app.services.rag_service import answer_question


router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    request: Request
):
    try:
        vector_store = request.app.state.vector_store

        return answer_question(
            vector_store=vector_store,
            query=payload.query,
            top_k=payload.top_k,
            filename=payload.filename,
            min_similarity=payload.min_similarity
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except (OSError, RuntimeError) as error:
        raise HTTPException(
            status_code=503,
            detail="No fue posible generar la respuesta documental."
        ) from error
