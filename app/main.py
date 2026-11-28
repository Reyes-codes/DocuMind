from fastapi import FastAPI

from app.config import settings
from app.api.health import router as health_router
from app.api.documents import router as documents_router


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Asistente inteligente de documentos basado en RAG"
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


@app.get("/")
def root():

    return {
        "message": "Bienvenido a DocuMind",
        "documentation": "/docs",
        "status": "running"
    }