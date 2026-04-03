from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from uuid import uuid4

from app.models import ProcessingJob, Project, Video, VideoSource
from app.services.job_manager import JobManager
from app.services.preprocessing_service import PreprocessingService
from app.services.repository import InMemoryRepository


class PreprocessingServiceTest(TestCase):
    def test_build_segments_and_transcript_scaffold(self) -> None:
        with TemporaryDirectory() as tmp:
            repo = InMemoryRepository(Path(tmp) / "data")
            manager = JobManager(repo)
            service = PreprocessingService(repo, manager, Path(tmp) / "data")

            segments_path = service._build_segments(
                video_id=uuid4(),
                metadata={"duration": 65.0},
            )
            transcript_path = service._initialize_transcript(
                video_id=uuid4(),
                segments_path=segments_path,
            )

            self.assertTrue(segments_path.exists())
            self.assertTrue(transcript_path.exists())

    def test_fail_job_updates_status(self) -> None:
        with TemporaryDirectory() as tmp:
            repo = InMemoryRepository(Path(tmp) / "data")
            manager = JobManager(repo)
            service = PreprocessingService(repo, manager, Path(tmp) / "data")

            project = repo.add_project(Project(name="demo"))
            video = repo.add_video(Video(project_id=project.id, source=VideoSource.upload, local_path="x.mp4"))
            job = repo.add_job(ProcessingJob(project_id=project.id, video_id=video.id))

            service.fail_job(job.id, "boom")
            updated = repo.get_job(str(job.id))
            assert updated is not None
            self.assertEqual(updated.status.value, "failed")
            self.assertEqual(updated.error_message, "boom")
