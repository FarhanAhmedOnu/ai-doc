from fastapi import FastAPI

app = FastAPI(title="Document Intelligence API", version="0.1.0")


@app.get("/api/v1/health", tags=["health"])
def health():
    return {"status": "ok", "service": "document-intelligence", "version": "0.1.0"}