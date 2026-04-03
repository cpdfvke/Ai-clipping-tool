# AI Clipping Tool (Phase 1 + 2 MVP)

Dieses Repository enthält die ersten beiden Entwicklungsphasen:
- **Phase 1:** Grundarchitektur (Projekt/Video/Job)
- **Phase 2:** Ingestion + Preprocessing-Artefakte

## Enthaltene Module

- `backend/app/api/routes.py`: HTTP-API für Projekte, Videos, Jobs, Preprocessing
- `backend/app/services/ingestion_service.py`: Upload/YouTube-Registrierung
- `backend/app/services/preprocessing_service.py`: Download, Metadaten, Audio, Segmente, Transkript-Grundlage
- `backend/app/services/job_manager.py`: Jobstatus-Logik
- `backend/app/services/repository.py`: Austauschbare Persistenzschicht (aktuell in-memory)
- `frontend/index.html`: simples UI für End-to-End-Flow
- `docs/roadmap_de.md`: Phasenplan

## Schnellstart

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Dann im Browser öffnen:
- `http://localhost:8000/`
- Healthcheck: `http://localhost:8000/health`

## API-Endpunkte

### Phase 1
- `POST /api/projects`
- `POST /api/videos/upload?project_id=<UUID>`
- `POST /api/videos/youtube`
- `POST /api/jobs/start`
- `GET /api/jobs/{job_id}`

### Phase 2
- `POST /api/jobs/{job_id}/run-preprocessing`

Diese Phase erzeugt pro Video:
- Metadaten-JSON
- extrahierte Audio-Datei (WAV, mono, 16kHz)
- Segmentliste (aktuell 30s-Fenster)
- Transkript-Grundgerüst mit Zeitbereichen

## Externe Tools

Phase 2 nutzt System-Binaries:
- `ffprobe`
- `ffmpeg`
- `yt-dlp` (bei YouTube-Links)

Fehlende Tools werden als Fehler im Jobstatus (`failed`) dokumentiert.
