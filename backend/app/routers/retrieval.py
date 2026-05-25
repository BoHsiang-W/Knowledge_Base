from __future__ import annotations

from fastapi import APIRouter

from backend.app.models.contracts import RetrievalRequest, RetrievalResponse, SourcePageResponse
from backend.app.services.qdrant_service import qdrant_service

router = APIRouter(prefix="", tags=["retrieval"])


@router.post("/retrieve", response_model=RetrievalResponse)
def retrieve(request: RetrievalRequest) -> RetrievalResponse:
    chunks = qdrant_service.search(query=request.query, top_k=request.top_k, filters=request.filters)
    return RetrievalResponse(results=chunks)


@router.get("/source/{pdf_id}/page/{page}", response_model=SourcePageResponse)
def source_page(pdf_id: str, page: int) -> SourcePageResponse:
    return SourcePageResponse(
        pdf_id=pdf_id,
        page=page,
        source_path=f"pdfs/processed/{pdf_id}.pdf",
        metadata={"resolver": "stub", "note": "Implement source metadata lookup in Day 5"},
    )
