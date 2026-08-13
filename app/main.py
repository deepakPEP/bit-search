from fastapi import FastAPI

from app.api.search import router as search_router
from app.config import MODEL_PROVIDER


app = FastAPI(
    title="BitSearch",
    version="0.1.0",
)


app.include_router(
    search_router,
    prefix="/api/v1",
)


@app.get("/")
async def root():
    return {
        "service": "bitsearch",
        "model": MODEL_PROVIDER,
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "model": MODEL_PROVIDER,
    }
