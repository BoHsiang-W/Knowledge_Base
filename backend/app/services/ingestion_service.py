from __future__ import annotations

import hashlib
import re
from pathlib import Path

from backend.app.services.job_store import job_store
from backend.app.settings import settings


_SAFE_FILENAME = re.compile(r"^[A-Za-z0-9._-]+$")


class IngestionService:
    def normalize_filename(self, filename: str) -> str:
        cleaned = filename.strip().replace(" ", "_")
        cleaned = re.sub(r"[^A-Za-z0-9._-]", "", cleaned)
        return cleaned.lower()

    def validate_filename(self, filename: str) -> None:
        if not _SAFE_FILENAME.match(filename):
            raise ValueError("Filename contains unsafe characters")
        if not filename.lower().endswith(".pdf"):
            raise ValueError("File extension must be .pdf")

    def compute_sha256(self, file_path: Path) -> str:
        sha = hashlib.sha256()
        with file_path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                sha.update(chunk)
        return sha.hexdigest()

    def process_job(self, job_id: str, pdf_path: Path, metadata: dict | None = None) -> None:
        job_store.set_processing(job_id)
        try:
            file_hash = self.compute_sha256(pdf_path)
            out = {
                "pdf_path": str(pdf_path),
                "pdf_hash": file_hash,
                "metadata": metadata or {},
                "pipeline": "native-extract-then-ocr-fallback",
            }
            job_store.set_completed(job_id, output=out)
        except Exception as exc:
            job_store.set_failed(job_id, code="ingest_failed", message=str(exc))

    def inbox_dir(self) -> Path:
        root = Path(settings.kb_root_path).resolve()
        inbox = Path(settings.pdf_inbox_path)
        if not inbox.is_absolute():
            inbox = root / inbox
        inbox.mkdir(parents=True, exist_ok=True)
        return inbox


ingestion_service = IngestionService()
