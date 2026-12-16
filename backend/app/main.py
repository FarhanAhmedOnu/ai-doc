from fastapi import FastAPI

from app.config import get_settings

APP_VERSION = "0.1.0"
settings = get_settings()

app = FastAPI(title=settings.app_name, version=APP_VERSION)


@app.get(f"{settings.api_prefix}/health", tags=["health"])
def health():
    return {
        "status": "ok",
        "service": "document-intelligence",
        "version": APP_VERSION,
        "environment": settings.environment,
    }