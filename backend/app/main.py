from fastapi import FastAPI
from fastapi.responses import JSONResponse

from backend.app.routers import chat, ingestion, retrieval

app = FastAPI(title="KB Backend", version="0.1.0")


@app.get("/health")
def health() -> JSONResponse:
    return JSONResponse({"status": "ok", "service": "kb-backend"})


app.include_router(ingestion.router)
app.include_router(retrieval.router)
app.include_router(chat.router)
