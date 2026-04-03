from __future__ import annotations

from datetime import datetime
from uuid import UUID

from app.models import ProcessingJob, ProcessingStatus
from app.services.repository import InMemoryRepository


class JobManager:
    """Coordinates async-ready processing status updates."""

    def __init__(self, repository: InMemoryRepository) -> None:
        self.repository = repository

    def create_job(self, project_id: UUID, video_id: UUID) -> ProcessingJob:
        job = ProcessingJob(project_id=project_id, video_id=video_id)
        return self.repository.add_job(job)

    def update_status(
        self,
        job_id: UUID,
        status: ProcessingStatus,
        progress: int,
        current_step: str,
        error_message: str | None = None,
    ) -> ProcessingJob:
        job = self.repository.get_job(str(job_id))
        if job is None:
            raise ValueError(f"Job {job_id} not found")

        job.status = status
        job.progress = progress
        job.current_step = current_step
        job.error_message = error_message
        job.updated_at = datetime.utcnow()
        return self.repository.update_job(job)
