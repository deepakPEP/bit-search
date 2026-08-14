from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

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


app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static",
)


@app.get("/")
async def root():
    return FileResponse("app/static/index.html")


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "model": MODEL_PROVIDER,
    }
