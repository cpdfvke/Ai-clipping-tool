# Entwicklungsphasen (MVP-first)

## Phase 1 (implementiert)

**Ziel:** Stabiles Grundgerüst mit Upload + YouTube-Link + Jobstart.

**Warum wichtig:** Ohne zuverlässige Projekt-/Video-/Job-Struktur werden spätere KI-Module schwer wartbar.

**Definition of Done (Phase 1):**
- Projekt anlegen
- Video-Upload registrieren
- YouTube-Link registrieren
- Verarbeitungsjob starten und Status abrufen

## Phase 2 (implementiert)

**Ziel:** Video-Ingestion und Preprocessing für die nächste KI-Stufe bereitstellen.

**Warum wichtig:** Bevor Analyse/Scoring starten kann, braucht das System normalisierte Artefakte.

**Definition of Done (Phase 2):**
- YouTube-Quelle (per `yt-dlp`) oder Upload-Datei als lokale Videoquelle auflösen
- Video-Metadaten via `ffprobe` extrahieren und speichern
- Audio als 16kHz-Mono-WAV via `ffmpeg` extrahieren
- Segment-Basis (30s-Fenster) erzeugen
- Transkript-Grundgerüst mit Zeitabschnitten speichern

## Nächste Phasen
- Phase 3: Speech-to-Text + Timestamped Transcript
- Phase 4: Regelbasierte Clip-Erkennung (Text + Peaks)
- Phase 5: Visuelle Analyse
- Phase 6: Virality Scoring + Ranking
- Phase 7: 9:16 Auto-Reframing
- Phase 8: Untertitel-System
- Phase 9: Multi-Clip Preview
- Phase 10: Export
- Phase 11: Feintuning/Erweiterungen
