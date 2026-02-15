# Video and YT Automation Backend

FastAPI service that orchestrates the entire Video and YT Automaion pipeline: script generation (Gemini), scene narration (Edge TTS), stock footage fetching (Pexels), timeline-aware video assembly (ffmpeg), subtitle creation (faster-whisper), thumbnail generation, and optional direct upload to YouTube.

## Prerequisites

- Python 3.10+
- ffmpeg/ffprobe installed and available on `PATH`
- Google Cloud project with Vertex AI enabled (for Gemini models)
- Pexels API key (video search)
- YouTube Data API OAuth credentials (for uploads)

## Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

Create a `.env` file in `backend/`:

```
PROJECT_ID=your-gcp-project
LOCATION=us-central1
PEXELS_API_KEY=...
```

> `credentials.json` / `youtube-client-secret.json` are ignored via `.gitignore`; drop the OAuth files locally only.

## Running the API

```bash
uvicorn api_main:app --reload --port 8000
```

### Endpoints

| Method | Path        | Description |
| ------ | ----------- | ----------- |
| POST   | `/generate` | Runs the full pipeline and returns the final video/thumbnail URLs plus SEO metadata (title, description, keywords). |
| POST   | `/upload`   | Uploads the latest generated video to YouTube using the saved OAuth credentials. |
| GET    | `/health`   | Basic health probe. |

## Pipeline Overview

1. **Script & metadata** – `services/script_generator.py` prompts Gemini for scenes, title, description, and keywords.
2. **Voice** – `services/voice_generator.py` converts each narration to audio (Edge TTS).
3. **Audio merge & subtitles** – `services/video_assembler.py` + `services/subtitle_generator.py` merge audio, generate ASS subtitles via faster-whisper.
4. **Visuals** – `services/visual_fetcher.py` pulls clips from Pexels until total duration exceeds audio, ensuring no audio truncation.
5. **Video assembly** – `video_assembler.merge_videos` + `mux_video_audio_subs` build the final MP4 with burned subtitles.
6. **Thumbnail** – `services/thumbnail_generator.py` generates a 16:9 Gemini image.
7. **(Optional) Upload** – `youtube/upload_video.py` handles resumable upload plus thumbnail attempt.

thumbnail will work for verified yt accounts, currently the yt autoposting is not in production, so for testing purposes, contact me and i will add you as a test user.

Intermediate assets live under `assets/` and are cleaned after success; final artifacts remain in `assets/output/`.

## Testing / Troubleshooting

- Use `python main.py "Your Topic"` to run the pipeline without the API.
- Ensure ffmpeg is installed: `ffmpeg -version`.
- For thumbnail upload errors (403), ensure the YouTube channel allows custom thumbnails or skip that step.
- Logs surface in the terminal running the FastAPI server.
