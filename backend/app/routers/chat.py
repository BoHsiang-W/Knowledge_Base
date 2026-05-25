from __future__ import annotations

from fastapi import APIRouter

from backend.app.models.contracts import ChatRequest, ChatResponse
from backend.app.services.claude_service import claude_service
from backend.app.services.qdrant_service import qdrant_service

router = APIRouter(prefix="", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    chunks = qdrant_service.search(query=request.query, top_k=request.top_k, filters=request.filters)
    answer, citations, confidence = claude_service.answer_with_citations(request.query, chunks)
    return ChatResponse(answer=answer, citations=citations, confidence=confidence)
