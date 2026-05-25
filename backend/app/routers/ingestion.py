from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, File, HTTPException, Request, UploadFile, status

from backend.app.models.contracts import IngestRequest, IngestResponse, JobStatusResponse, UploadResponse
from backend.app.services.ingestion_service import ingestion_service
from backend.app.services.job_store import job_store
from backend.app.settings import settings

router = APIRouter(prefix="", tags=["ingestion"])


@router.post("/upload/pdf", response_model=UploadResponse)
async def upload_pdf(request: Request, background_tasks: BackgroundTasks, file: UploadFile = File(...)) -> UploadResponse:
    mime = (file.content_type or "").lower()
    if mime not in settings.allowed_mime_set:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail={"code": "unsupported_mime", "message": f"Unsupported MIME type: {mime}"},
        )

    normalized_name = ingestion_service.normalize_filename(file.filename or "upload.pdf")
    try:
        ingestion_service.validate_filename(normalized_name)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "invalid_filename", "message": str(exc)},
        ) from exc

    content = await file.read()
    max_size = settings.max_upload_mb * 1024 * 1024
    if len(content) > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail={"code": "payload_too_large", "message": f"Max upload size is {settings.max_upload_mb} MB"},
        )

    target_path = ingestion_service.inbox_dir() / normalized_name
    target_path.write_bytes(content)

    job = job_store.create()
    audit = {
        "client": request.client.host if request.client else "unknown",
        "user_agent": request.headers.get("user-agent", "unknown"),
        "filename": normalized_name,
        "mime": mime,
        "size": len(content),
    }
    background_tasks.add_task(ingestion_service.process_job, job.job_id, target_path, audit)

    return UploadResponse(job_id=job.job_id, filename=normalized_name, status=job.status)


@router.post("/ingest/pdf", response_model=IngestResponse)
def ingest_pdf(request: IngestRequest, background_tasks: BackgroundTasks) -> IngestResponse:
    if not request.pdf_path:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "missing_pdf_path", "message": "pdf_path is required for this MVP endpoint"},
        )

    pdf_path = Path(request.pdf_path)
    if not pdf_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "pdf_not_found", "message": f"PDF not found: {pdf_path}"},
        )

    job = job_store.create()
    metadata = {"pdf_id": request.pdf_id, "category": request.category, "tags": request.tags}
    background_tasks.add_task(ingestion_service.process_job, job.job_id, pdf_path, metadata)
    return IngestResponse(job_id=job.job_id, status=job.status)


@router.get("/ingest/status/{job_id}", response_model=JobStatusResponse)
def ingest_status(job_id: str) -> JobStatusResponse:
    job = job_store.get(job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "job_not_found", "message": f"Unknown job_id: {job_id}"},
        )
    return job
