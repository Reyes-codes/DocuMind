from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI


from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

from app.config import settings
from app.api.health import router as health_router
from app.api.documents import router as documents_router
from app.api.search import router as search_router
from app.api.chat import router as chat_router
from app.services.vector_store import VectorStore


@asynccontextmanager
async def lifespan(app: FastAPI):

    base_directory = Path(__file__).resolve().parent.parent

    persist_directory = (
        base_directory / settings.vector_store_path
    )

    app.state.vector_store = VectorStore(
        persist_directory=str(persist_directory),
        collection_name=settings.vector_collection_name
    )

    try:
        yield
    finally:
        app.state.vector_store.close()
        del app.state.vector_store


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Asistente inteligente de documentos basado en RAG",
    lifespan=lifespan
)


app.include_router(
    health_router,
    prefix="/api",
    tags=["Health"]
)

app.include_router(
    documents_router,
    prefix="/api",
    tags=["Documents"]
)

app.include_router(
    search_router,
    prefix="/api",
    tags=["Search"]
)

app.include_router(
    chat_router,
    prefix="/api",
    tags=["Chat"]
)


@app.get("/")
def root():

    return {
        "message": "Bienvenido a DocuMind",
        "documentation": "/docs",
        "status": "running"
    }
