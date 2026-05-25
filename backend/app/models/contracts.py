from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class JobState(str, Enum):
    queued = "queued"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class ErrorPayload(BaseModel):
    code: str
    message: str
    details: dict | None = None


class UploadResponse(BaseModel):
    job_id: str
    filename: str
    status: JobState


class IngestRequest(BaseModel):
    pdf_path: str | None = None
    pdf_id: str | None = None
    category: str | None = None
    tags: list[str] = Field(default_factory=list)


class IngestResponse(BaseModel):
    job_id: str
    status: JobState


class JobStatusResponse(BaseModel):
    job_id: str
    status: JobState
    created_at: datetime
    updated_at: datetime
    error: ErrorPayload | None = None
    output: dict | None = None


class RetrievalRequest(BaseModel):
    query: str
    top_k: int = 5
    filters: dict = Field(default_factory=dict)


class RetrievalChunk(BaseModel):
    chunk_id: str
    pdf_id: str
    page: int
    section: str | None = None
    score: float
    text: str


class RetrievalResponse(BaseModel):
    results: list[RetrievalChunk]


class ChatRequest(BaseModel):
    query: str
    top_k: int = 5
    filters: dict = Field(default_factory=dict)


class Citation(BaseModel):
    pdf_id: str
    page: int
    chunk_id: str
    snippet: str


class ChatResponse(BaseModel):
    answer: str
    citations: list[Citation]
    confidence: float


class SourcePageResponse(BaseModel):
    pdf_id: str
    page: int
    source_path: str
    metadata: dict = Field(default_factory=dict)
