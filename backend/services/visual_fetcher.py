from typing import List, Optional

import requests

from config import PEXELS_API_KEY
from services.video_assembler import get_media_duration_seconds


def _sanitize_topic(topic: str) -> str:
    return "".join(c for c in topic if c.isalnum() or c in (" ", "_")).strip().replace(" ", "_")


def fetch_visuals(
    topic: str,
    max_clips: int = 1,
    prefix: Optional[str] = None,
    max_pages: int = 5,
) -> List[str]:
    """Fetch a bounded number of video clips for a topic."""

    headers = {"Authorization": PEXELS_API_KEY}
    per_page = max(1, max_clips)
    safe_topic = prefix or _sanitize_topic(topic)
    clip_index = 0
    paths: List[str] = []
    page = 1

    while True:
        params = {"query": topic, "per_page": per_page, "page": page}
        response = requests.get(
            "https://api.pexels.com/videos/search",
            headers=headers,
            params=params,
            timeout=30,
        )
        response.raise_for_status()
        videos = response.json().get("videos", [])
        if not videos:
            break

        for video in videos:
            video_files = video.get("video_files") or []
            if not video_files:
                continue

            url = video_files[0]["link"]
            video_response = requests.get(url, timeout=60)
            video_response.raise_for_status()

            path = f"assets/visuals/{safe_topic}_clip_{clip_index}.mp4"
            with open(path, "wb") as file_handle:
                file_handle.write(video_response.content)

            clip_index += 1
            paths.append(path)

            if len(paths) >= max_clips:
                break

        if len(paths) >= max_clips:
            break

        page += 1
        if page > max_pages:
            break

    return paths


def fetch_visuals_for_scenes(
    scenes,
    target_duration: float,
    clips_per_scene: int = 1,
    max_total_clips: int = 40,
    max_scene_passes: int = 3,
    buffer_seconds: float = 0.5,
):
    """Fetch visuals scene-by-scene until cumulative duration >= target."""

    if not scenes:
        return []

    desired_duration = max(0.5, target_duration + buffer_seconds)
    collected: List[str] = []
    total_duration = 0.0

    for scene_pass in range(max_scene_passes):
        for scene in scenes:
            if total_duration >= desired_duration or len(collected) >= max_total_clips:
                break

            keywords = scene.get("visual_keywords") or scene.get("narration") or ""
            prefix = f"scene_{scene.get('scene', 0)}_pass_{scene_pass}"
            new_clips = fetch_visuals(
                keywords,
                max_clips=max(1, clips_per_scene),
                prefix=prefix,
            )

            for clip_path in new_clips:
                duration = get_media_duration_seconds(clip_path)
                collected.append(clip_path)
                total_duration += duration
                if total_duration >= desired_duration or len(collected) >= max_total_clips:
                    break

        if total_duration >= desired_duration or len(collected) >= max_total_clips:
            break

    return collected
