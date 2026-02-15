from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

import main as pipeline


router = APIRouter(prefix="", tags=["generation"])


class GenerateRequest(BaseModel):
  topic: str


@router.post("/generate")
def generate_video(payload: GenerateRequest, request: Request):
  """
  Trigger the Astronova pipeline to generate a video for a given topic.

  Returns the public URL of the final video file so the frontend can play it.
  """
  topic = payload.topic.strip()
  if not topic:
    raise HTTPException(status_code=400, detail="Topic must not be empty.")

  try:
    result = pipeline.main(topic)
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Video generation failed: {e}") from e

  # By convention, the pipeline writes here.
  base = str(request.base_url).rstrip("/")
  video_url = f"{base}/assets/output/final_video.mp4"
  thumbnail_url = f"{base}/assets/output/thumbnail.png"

  return {
    "videoUrl": video_url,
    "thumbnailUrl": thumbnail_url,
    "title": result.get("title"),
    "description": result.get("description"),
    "keywords": result.get("keywords", []),
  }


@router.get("/health")
def health():
  return {"status": "ok"}

