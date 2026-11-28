from fastapi import FastAPI

from app.config import settings
from app.api.health import router as health_router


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


@app.get("/")
def root():

    return {
        "message": "Bienvenido a DocuMind",
        "documentation": "/docs",
        "status": "running"
    }