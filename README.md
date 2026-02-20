### © 2025 ARTH ARVIND. Licensed under MIT License. (github.com/anuj18x0)
# Video and YT Automation

AI-assisted video studio that turns a single topic into a narrated, captioned, stock-footage YouTube short and optionally uploads it directly. The repo is split into a FastAPI backend (pipeline + uploads) and a Next.js frontend (operator UI).

https://drive.google.com/file/d/1HO7vm5zDJC_sn-R3EiSofMUnFkwX2z-R/view?usp=sharing

## Architecture

```
Video and YT Automaion/
├─ backend/   # FastAPI, ffmpeg orchestration, Gemini, Edge TTS, Pexels, YouTube upload
└─ frontend/  # Next.js App Router UI to trigger generation and uploads
```

### Pipeline Highlights

1. **Script package** – Gemini (Vertex AI) returns scenes + SEO metadata (title, description, keywords).
2. **Voice** – Edge TTS narrates each scene; audio clips are concatenated.
3. **Subtitles** – faster-whisper creates word-level ASS subtitles.
4. **Visuals** – Pexels clips fetched per scene until total duration exceeds audio.
5. **Video assembly** – ffmpeg joins visuals, applies audio, trims to audio length, and burns subtitles.
6. **Thumbnail** – Gemini image model outputs a 16:9 thumbnail.
7. **Upload (optional)** – YouTube Data API resumable upload plus thumbnail attempt.

## Requirements

- Python 3.10+
- Node.js 18+
- ffmpeg / ffprobe on PATH
- Google Cloud project with Vertex AI & Gemini access
- Pexels API key
- YouTube Data API OAuth credentials (for uploads)

## Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate     # or source venv/bin/activate
pip install -r requirements.txt
```

Environment (`backend/.env`):

```
PROJECT_ID=your-gcp-project
LOCATION=us-central1
PEXELS_API_KEY=...
```

Place Gemini service account and OAuth files (`credentials.json`, `youtube-client-secret.json`) locally—both are gitignored.

Run the API:

```bash
uvicorn api_main:app --reload --port 8000
```

See `backend/README.md` for endpoint docs and troubleshooting.

## Frontend Setup

```bash
cd frontend
npm install
```

Environment (`frontend/.env.local`):

```
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

Start the UI:

```bash
npm run dev
```

The interface at http://localhost:3000 lets you submit a topic, preview results, and edit/upload metadata. Details live in `frontend/README.md`.

## Typical Workflow

1. Run backend (`uvicorn ...`).
2. Run frontend (`npm run dev`).
3. In the UI, enter a topic → wait for processing → preview video + thumbnail.
4. Optionally tweak SEO metadata and press **Upload** to push to YouTube.

## Deployment Notes

- Backend expects ffmpeg & GPU-less inference (Edge TTS, faster-whisper base). Adjust for production infra as needed.
- Ensure environment secrets (Pexels, Vertex AI, YouTube) are injected via secure config stores.
- Frontend can deploy to Vercel/Netlify; set `NEXT_PUBLIC_BACKEND_URL` to the public API endpoint.

## Contributing

- Use the service modules under `backend/services/` for pipeline changes.
- Keep front/back READMEs in sync when altering environment variables or endpoints.
- Prefer small pull requests with clear testing notes.
