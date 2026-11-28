from fastapi import APIRouter
from app.config import settings


router = APIRouter()


@router.get("/health")
def health_check():

    return {
        "status": "ok",
        "application": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env
    }