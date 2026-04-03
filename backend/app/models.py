from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, HttpUrl


class VideoSource(str, Enum):
    upload = "upload"
    youtube = "youtube"


class ProcessingStatus(str, Enum):
    queued = "queued"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class Project(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Video(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    project_id: UUID
    source: VideoSource
    original_filename: Optional[str] = None
    youtube_url: Optional[HttpUrl] = None
    local_path: Optional[str] = None
    duration_seconds: Optional[float] = None
    audio_path: Optional[str] = None
    metadata_path: Optional[str] = None
    segments_path: Optional[str] = None
    transcript_path: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ClipSuggestion(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    project_id: UUID
    video_id: UUID
    start_seconds: float
    end_seconds: float
    virality_score: Optional[float] = None
    reason: Optional[str] = None


class ProcessingJob(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    project_id: UUID
    video_id: UUID
    status: ProcessingStatus = ProcessingStatus.queued
    progress: int = 0
    current_step: str = "queued"
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Segment(BaseModel):
    start_seconds: float
    end_seconds: float


class PreprocessingArtifacts(BaseModel):
    metadata_path: str
    audio_path: str
    segments_path: str
    transcript_path: str


class CreateProjectRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class YouTubeIngestRequest(BaseModel):
    project_id: UUID
    youtube_url: HttpUrl


class StartJobRequest(BaseModel):
    project_id: UUID
    video_id: UUID


class JobResponse(BaseModel):
    job: ProcessingJob


class PreprocessJobResponse(BaseModel):
    job: ProcessingJob
    video: Video
    artifacts: Optional[PreprocessingArtifacts] = None
