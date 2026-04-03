from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.services.ingestion_service import IngestionService
from app.services.job_manager import JobManager
from app.services.preprocessing_service import PreprocessingService
from app.services.repository import InMemoryRepository

app = FastAPI(title="AI Clipping Tool API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

project_root = Path(__file__).resolve().parents[2]
storage_root = project_root / "data"
frontend_dir = project_root / "frontend"

repository = InMemoryRepository(storage_dir=storage_root)
ingestion_service = IngestionService(repository=repository, upload_dir=storage_root / "uploads")
job_manager = JobManager(repository=repository)
preprocessing_service = PreprocessingService(
    repository=repository,
    job_manager=job_manager,
    storage_root=storage_root,
)

app.include_router(router)
app.mount("/", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")


@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
