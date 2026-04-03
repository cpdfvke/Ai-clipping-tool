from __future__ import annotations

import json
import subprocess
from pathlib import Path
from uuid import UUID

from app.models import PreprocessingArtifacts, ProcessingStatus, Segment, Video, VideoSource
from app.services.job_manager import JobManager
from app.services.repository import InMemoryRepository


class PreprocessingService:
    """Phase 2: converts ingested videos into analysis-ready artifacts."""

    def __init__(
        self,
        repository: InMemoryRepository,
        job_manager: JobManager,
        storage_root: Path,
    ) -> None:
        self.repository = repository
        self.job_manager = job_manager
        self.storage_root = storage_root
        self.videos_dir = self.storage_root / "videos"
        self.audio_dir = self.storage_root / "audio"
        self.metadata_dir = self.storage_root / "metadata"
        self.segments_dir = self.storage_root / "segments"
        self.transcripts_dir = self.storage_root / "transcripts"

        for path in [
            self.videos_dir,
            self.audio_dir,
            self.metadata_dir,
            self.segments_dir,
            self.transcripts_dir,
        ]:
            path.mkdir(parents=True, exist_ok=True)

    def run_preprocessing(self, job_id: UUID) -> tuple[Video, PreprocessingArtifacts]:
        job = self.repository.get_job(str(job_id))
        if job is None:
            raise ValueError(f"Job {job_id} not found")

        video = self.repository.get_video(str(job.video_id))
        if video is None:
            raise ValueError(f"Video {job.video_id} not found")

        self.job_manager.update_status(job.id, ProcessingStatus.processing, 10, "resolve_input")
        input_path = self._resolve_input_video(video)

        self.job_manager.update_status(job.id, ProcessingStatus.processing, 30, "extract_metadata")
        metadata, metadata_path = self._extract_metadata(video.id, input_path)

        self.job_manager.update_status(job.id, ProcessingStatus.processing, 60, "extract_audio")
        audio_path = self._extract_audio(video.id, input_path)

        self.job_manager.update_status(job.id, ProcessingStatus.processing, 80, "segment_video")
        segments_path = self._build_segments(video.id, metadata)

        self.job_manager.update_status(job.id, ProcessingStatus.processing, 90, "init_transcript")
        transcript_path = self._initialize_transcript(video.id, segments_path)

        video.local_path = str(input_path)
        video.duration_seconds = float(metadata.get("duration", 0.0))
        video.metadata_path = str(metadata_path)
        video.audio_path = str(audio_path)
        video.segments_path = str(segments_path)
        video.transcript_path = str(transcript_path)
        self.repository.update_video(video)

        self.job_manager.update_status(job.id, ProcessingStatus.completed, 100, "phase2_done")

        artifacts = PreprocessingArtifacts(
            metadata_path=str(metadata_path),
            audio_path=str(audio_path),
            segments_path=str(segments_path),
            transcript_path=str(transcript_path),
        )
        return video, artifacts

    def fail_job(self, job_id: UUID, reason: str) -> None:
        self.job_manager.update_status(
            job_id,
            ProcessingStatus.failed,
            progress=100,
            current_step="phase2_failed",
            error_message=reason,
        )

    def _resolve_input_video(self, video: Video) -> Path:
        if video.source == VideoSource.upload and video.local_path:
            return Path(video.local_path)

        if video.source == VideoSource.youtube and video.youtube_url:
            destination = self.videos_dir / f"{video.id}.mp4"
            cmd = [
                "yt-dlp",
                "--no-playlist",
                "-f",
                "mp4/best",
                "-o",
                str(destination),
                str(video.youtube_url),
            ]
            self._run_command(cmd, "YouTube download failed")
            return destination

        raise ValueError("Video input is incomplete")

    def _extract_metadata(self, video_id: UUID, input_path: Path) -> tuple[dict, Path]:
        cmd = [
            "ffprobe",
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(input_path),
        ]
        output = self._run_command(cmd, "Metadata extraction failed")
        payload = json.loads(output)

        duration = payload.get("format", {}).get("duration")
        metadata = {
            "duration": float(duration) if duration else 0.0,
            "format": payload.get("format", {}).get("format_name"),
            "size": payload.get("format", {}).get("size"),
            "video_streams": [s for s in payload.get("streams", []) if s.get("codec_type") == "video"],
            "audio_streams": [s for s in payload.get("streams", []) if s.get("codec_type") == "audio"],
        }

        metadata_path = self.metadata_dir / f"{video_id}.json"
        metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        return metadata, metadata_path

    def _extract_audio(self, video_id: UUID, input_path: Path) -> Path:
        audio_path = self.audio_dir / f"{video_id}.wav"
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(input_path),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            str(audio_path),
        ]
        self._run_command(cmd, "Audio extraction failed")
        return audio_path

    def _build_segments(self, video_id: UUID, metadata: dict) -> Path:
        duration = float(metadata.get("duration", 0.0))
        chunk_size = 30.0
        segments: list[Segment] = []

        start = 0.0
        while start < duration:
            end = min(start + chunk_size, duration)
            segments.append(Segment(start_seconds=round(start, 3), end_seconds=round(end, 3)))
            start = end

        segments_path = self.segments_dir / f"{video_id}.json"
        segments_path.write_text(
            json.dumps([segment.model_dump() for segment in segments], indent=2),
            encoding="utf-8",
        )
        return segments_path

    def _initialize_transcript(self, video_id: UUID, segments_path: Path) -> Path:
        segments = json.loads(segments_path.read_text(encoding="utf-8"))
        base_transcript = {
            "video_id": str(video_id),
            "language": None,
            "entries": [
                {
                    "start_seconds": segment["start_seconds"],
                    "end_seconds": segment["end_seconds"],
                    "text": "",
                    "confidence": None,
                }
                for segment in segments
            ],
        }

        transcript_path = self.transcripts_dir / f"{video_id}.json"
        transcript_path.write_text(json.dumps(base_transcript, indent=2), encoding="utf-8")
        return transcript_path

    @staticmethod
    def _run_command(cmd: list[str], err_msg: str) -> str:
        try:
            completed = subprocess.run(cmd, check=True, text=True, capture_output=True)
            return completed.stdout
        except FileNotFoundError as exc:
            raise RuntimeError(f"Missing binary: {cmd[0]}") from exc
        except subprocess.CalledProcessError as exc:
            stderr = exc.stderr.strip() if exc.stderr else ""
            raise RuntimeError(f"{err_msg}. {stderr}") from exc
