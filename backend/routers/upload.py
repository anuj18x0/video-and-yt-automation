from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from youtube import upload_video


router = APIRouter(prefix="", tags=["youtube"])


class UploadRequest(BaseModel):
  videoUrl: str | None = None  # optional, backend can ignore and use local path
  title: str
  description: str | None = None
  keywords: str | None = None
  category: str = "22"
  privacyStatus: str = "private"


@router.post("/upload")
def upload_to_youtube(payload: UploadRequest):
  """
  Upload the generated final video to YouTube using the YouTube Data API.

  This uses the existing youtube/upload_video.py helpers under the hood.
  """
  if not payload.title.strip():
    raise HTTPException(status_code=400, detail="Title is required for upload.")

  if payload.privacyStatus not in upload_video.VALID_PRIVACY_STATUSES:
    raise HTTPException(
      status_code=400,
      detail=f"privacyStatus must be one of {upload_video.VALID_PRIVACY_STATUSES}",
    )

  # We always upload the canonical output video produced by the pipeline.
  # If you later support multiple outputs, you can map videoUrl to a path.
  video_file = "assets/output/final_video.mp4"

  if not upload_video.os.path.exists(video_file):
    raise HTTPException(
      status_code=404,
      detail="Final video file not found. Please generate a video first.",
    )

  thumbnail_path = "assets/output/thumbnail.png"

  # Build an argparse-like object that upload_video.initialize_upload expects.
  class Options:
    def __init__(self):
      self.file = video_file
      self.title = payload.title
      self.description = payload.description or ""
      self.category = payload.category
      self.keywords = payload.keywords or ""
      self.privacyStatus = payload.privacyStatus
      self.thumbnail_path = thumbnail_path if upload_video.os.path.isfile(thumbnail_path) else None

  options = Options()

  try:
    youtube = upload_video.get_authenticated_service()
    video_id = upload_video.initialize_upload(youtube, options)
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"YouTube upload failed: {e}") from e

  return {"status": "uploaded", "videoId": video_id}

