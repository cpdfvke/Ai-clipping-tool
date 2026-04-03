from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.models import (
    CreateProjectRequest,
    JobResponse,
    PreprocessJobResponse,
    Project,
    StartJobRequest,
    Video,
    YouTubeIngestRequest,
)
from app.services.ingestion_service import IngestionService
from app.services.job_manager import JobManager
from app.services.preprocessing_service import PreprocessingService
from app.services.repository import InMemoryRepository

router = APIRouter(prefix="/api")


def get_repository() -> InMemoryRepository:
    from app.main import repository

    return repository


def get_ingestion_service(
    repo: Annotated[InMemoryRepository, Depends(get_repository)],
) -> IngestionService:
    from app.main import ingestion_service

    return ingestion_service


def get_job_manager(
    repo: Annotated[InMemoryRepository, Depends(get_repository)],
) -> JobManager:
    from app.main import job_manager

    return job_manager


def get_preprocessing_service(
    repo: Annotated[InMemoryRepository, Depends(get_repository)],
) -> PreprocessingService:
    from app.main import preprocessing_service

    return preprocessing_service


@router.post("/projects", response_model=Project)
def create_project(
    payload: CreateProjectRequest,
    repo: Annotated[InMemoryRepository, Depends(get_repository)],
) -> Project:
    project = Project(name=payload.name)
    return repo.add_project(project)


@router.post("/videos/upload", response_model=Video)
async def upload_video(
    project_id: UUID,
    file: UploadFile = File(...),
    repo: InMemoryRepository = Depends(get_repository),
    ingestion: IngestionService = Depends(get_ingestion_service),
) -> Video:
    if repo.get_project(str(project_id)) is None:
        raise HTTPException(status_code=404, detail="Project not found")

    content = await file.read()
    video = ingestion.register_uploaded_video(project_id, file.filename, content)
    return video


@router.post("/videos/youtube", response_model=Video)
def add_youtube_video(
    payload: YouTubeIngestRequest,
    repo: Annotated[InMemoryRepository, Depends(get_repository)],
    ingestion: Annotated[IngestionService, Depends(get_ingestion_service)],
) -> Video:
    if repo.get_project(str(payload.project_id)) is None:
        raise HTTPException(status_code=404, detail="Project not found")

    return ingestion.register_youtube_video(payload.project_id, str(payload.youtube_url))


@router.post("/jobs/start", response_model=JobResponse)
def start_processing_job(
    payload: StartJobRequest,
    repo: Annotated[InMemoryRepository, Depends(get_repository)],
    manager: Annotated[JobManager, Depends(get_job_manager)],
) -> JobResponse:
    if repo.get_project(str(payload.project_id)) is None:
        raise HTTPException(status_code=404, detail="Project not found")
    if repo.get_video(str(payload.video_id)) is None:
        raise HTTPException(status_code=404, detail="Video not found")

    job = manager.create_job(payload.project_id, payload.video_id)
    return JobResponse(job=job)


@router.post("/jobs/{job_id}/run-preprocessing", response_model=PreprocessJobResponse)
def run_phase2_preprocessing(
    job_id: UUID,
    repo: Annotated[InMemoryRepository, Depends(get_repository)],
    preprocessor: Annotated[PreprocessingService, Depends(get_preprocessing_service)],
) -> PreprocessJobResponse:
    if repo.get_job(str(job_id)) is None:
        raise HTTPException(status_code=404, detail="Job not found")

    try:
        video, artifacts = preprocessor.run_preprocessing(job_id)
    except Exception as exc:  # propagate precise reason via job status
        preprocessor.fail_job(job_id, str(exc))
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    job = repo.get_job(str(job_id))
    if job is None:
        raise HTTPException(status_code=500, detail="Job missing after preprocessing")

    return PreprocessJobResponse(job=job, video=video, artifacts=artifacts)


@router.get("/jobs/{job_id}", response_model=JobResponse)
def get_job(
    job_id: UUID,
    repo: Annotated[InMemoryRepository, Depends(get_repository)],
) -> JobResponse:
    job = repo.get_job(str(job_id))
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobResponse(job=job)
