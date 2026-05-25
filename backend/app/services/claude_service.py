from __future__ import annotations

from backend.app.models.contracts import Citation, RetrievalChunk


class ClaudeService:
    """Request shaping stub for grounded responses with citations."""

    def answer_with_citations(self, query: str, chunks: list[RetrievalChunk]) -> tuple[str, list[Citation], float]:
        citations = [
            Citation(
                pdf_id=chunk.pdf_id,
                page=chunk.page,
                chunk_id=chunk.chunk_id,
                snippet=chunk.text[:220],
            )
            for chunk in chunks
        ]

        if not chunks:
            return (
                "I could not find enough grounded context in your KB for that question.",
                [],
                0.0,
            )

        answer = (
            "Grounded draft answer based on retrieved KB chunks. "
            "Replace this stub with a real Claude call in Day 5."
        )
        confidence = min(0.95, max(0.1, sum(chunk.score for chunk in chunks) / len(chunks)))
        return answer, citations, confidence


claude_service = ClaudeService()
