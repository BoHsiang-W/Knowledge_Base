from __future__ import annotations

from backend.app.models.contracts import RetrievalChunk
from backend.app.settings import settings


class QdrantService:
    """Placeholder Qdrant integration with deterministic payload expectations."""

    def __init__(self) -> None:
        self.collection_name = "kb_chunks_v1"
        self.embedding_model = settings.embedding_model
        self.embedding_dim = settings.embedding_dim

    def embed_text(self, text: str) -> list[float]:
        # Replace with a real OpenAI embedding call in Day 4.
        # This keeps integration points stable for text-embedding-3-large.
        _ = text
        return [0.0] * self.embedding_dim

    def upsert_chunks(self, chunks: list[dict]) -> int:
        # Wire qdrant-client here in Day 4; deterministic IDs should be provided by pipeline.
        return len(chunks)

    def search(self, query: str, top_k: int, filters: dict | None = None) -> list[RetrievalChunk]:
        # Stub return keeps the API contract stable while indexing is implemented.
        return [
            RetrievalChunk(
                chunk_id="demo-chunk-1",
                pdf_id="demo-pdf",
                page=1,
                section="abstract",
                score=0.42,
                text=f"Demo retrieval result for query: {query}",
            )
        ][: max(1, top_k)]


qdrant_service = QdrantService()
