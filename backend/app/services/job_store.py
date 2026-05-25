from datetime import datetime, timezone
from threading import Lock
from uuid import uuid4

from backend.app.models.contracts import ErrorPayload, JobState, JobStatusResponse


class JobStore:
    def __init__(self) -> None:
        self._lock = Lock()
        self._jobs: dict[str, JobStatusResponse] = {}

    def create(self) -> JobStatusResponse:
        now = datetime.now(timezone.utc)
        job = JobStatusResponse(
            job_id=str(uuid4()),
            status=JobState.queued,
            created_at=now,
            updated_at=now,
            error=None,
            output=None,
        )
        with self._lock:
            self._jobs[job.job_id] = job
        return job

    def get(self, job_id: str) -> JobStatusResponse | None:
        with self._lock:
            return self._jobs.get(job_id)

    def set_processing(self, job_id: str) -> None:
        self._set_state(job_id, JobState.processing)

    def set_completed(self, job_id: str, output: dict | None = None) -> None:
        with self._lock:
            job = self._jobs[job_id]
            job.status = JobState.completed
            job.updated_at = datetime.now(timezone.utc)
            job.output = output
            self._jobs[job_id] = job

    def set_failed(self, job_id: str, code: str, message: str, details: dict | None = None) -> None:
        with self._lock:
            job = self._jobs[job_id]
            job.status = JobState.failed
            job.updated_at = datetime.now(timezone.utc)
            job.error = ErrorPayload(code=code, message=message, details=details)
            self._jobs[job_id] = job

    def _set_state(self, job_id: str, state: JobState) -> None:
        with self._lock:
            job = self._jobs[job_id]
            job.status = state
            job.updated_at = datetime.now(timezone.utc)
            self._jobs[job_id] = job


job_store = JobStore()
