from __future__ import annotations

from pathlib import Path
from typing import Dict

from app.models import ClipSuggestion, ProcessingJob, Project, Video


class InMemoryRepository:
    """Phase-1/2 persistence abstraction.

    Can be swapped for Postgres/Redis later without touching API handlers.
    """

    def __init__(self, storage_dir: Path) -> None:
        self.storage_dir = storage_dir
        self.storage_dir.mkdir(parents=True, exist_ok=True)

        self.projects: Dict[str, Project] = {}
        self.videos: Dict[str, Video] = {}
        self.jobs: Dict[str, ProcessingJob] = {}
        self.clips: Dict[str, ClipSuggestion] = {}

    def add_project(self, project: Project) -> Project:
        self.projects[str(project.id)] = project
        return project

    def get_project(self, project_id: str) -> Project | None:
        return self.projects.get(project_id)

    def add_video(self, video: Video) -> Video:
        self.videos[str(video.id)] = video
        return video

    def update_video(self, video: Video) -> Video:
        self.videos[str(video.id)] = video
        return video

    def get_video(self, video_id: str) -> Video | None:
        return self.videos.get(video_id)

    def add_job(self, job: ProcessingJob) -> ProcessingJob:
        self.jobs[str(job.id)] = job
        return job

    def update_job(self, job: ProcessingJob) -> ProcessingJob:
        self.jobs[str(job.id)] = job
        return job

    def get_job(self, job_id: str) -> ProcessingJob | None:
        return self.jobs.get(job_id)
