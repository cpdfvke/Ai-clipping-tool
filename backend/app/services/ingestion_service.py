from __future__ import annotations

from pathlib import Path
from uuid import UUID

from app.models import Video, VideoSource
from app.services.repository import InMemoryRepository


class IngestionService:
    def __init__(self, repository: InMemoryRepository, upload_dir: Path) -> None:
        self.repository = repository
        self.upload_dir = upload_dir
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def register_uploaded_video(
        self,
        project_id: UUID,
        filename: str,
        file_bytes: bytes,
    ) -> Video:
        destination = self.upload_dir / filename
        destination.write_bytes(file_bytes)

        video = Video(
            project_id=project_id,
            source=VideoSource.upload,
            original_filename=filename,
            local_path=str(destination),
        )
        return self.repository.add_video(video)

    def register_youtube_video(self, project_id: UUID, youtube_url: str) -> Video:
        video = Video(
            project_id=project_id,
            source=VideoSource.youtube,
            youtube_url=youtube_url,
        )
        return self.repository.add_video(video)
