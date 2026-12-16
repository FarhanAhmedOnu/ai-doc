from fastapi import FastAPI
from sqlalchemy import text

from app.config import get_settings
from app.db import engine
from app.api.documents import router as documents_router

APP_VERSION = "0.1.0"
settings = get_settings()

app = FastAPI(title=settings.app_name, version=APP_VERSION)

# Health endpoints
@app.get(f"{settings.api_prefix}/health", tags=["health"])
def health():
    return {
        "status": "ok",
        "service": "document-intelligence",
        "version": APP_VERSION,
        "environment": settings.environment,
    }

@app.get(f"{settings.api_prefix}/health/ready", tags=["health"])
def readiness():
    checks = {}
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        checks["database"] = {"ok": True, "url": settings.database_url}
    except Exception as exc:
        checks["database"] = {"ok": False, "error": str(exc)[:200]}
    return {"ready": all(c["ok"] for c in checks.values()), "checks": checks}

# Include the document router with the /api/v1 prefix
app.include_router(documents_router, prefix=settings.api_prefix)