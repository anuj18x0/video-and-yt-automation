import sys
import os
import asyncio
import json

from services.script_generator import generate_script
from services.voice_generator import generate_voice
from services.visual_fetcher import fetch_visuals_for_scenes
from services.video_assembler import (
    concatenate_audio,
    merge_videos,
    mux_video_audio_subs,
    get_media_duration_seconds,
)
from services.thumbnail_generator import generate_thumbnail
from services.subtitle_generator import generate_word_level_ass


def ensure_directories():
    os.makedirs("assets/scripts", exist_ok=True)
    os.makedirs("assets/audio", exist_ok=True)
    os.makedirs("assets/visuals", exist_ok=True)
    os.makedirs("assets/output", exist_ok=True)


def cleanup_intermediate_assets():
    """Remove files inside scripts, visuals, and audio. Only output folder keeps its files."""
    for folder in ("assets/scripts", "assets/audio", "assets/visuals"):
        if not os.path.isdir(folder):
            continue
        for name in os.listdir(folder):
            path = os.path.join(folder, name)
            try:
                if os.path.isfile(path):
                    os.remove(path)
            except OSError:
                pass


def main(topic):

    ensure_directories()

    print("Generating structured script...")
    script_package = generate_script(topic)
    scenes = script_package.get("scenes", [])
    if not scenes:
        raise RuntimeError("Script generation returned no scenes.")

    # Save structured JSON script
    with open("assets/scripts/script.json", "w", encoding="utf-8") as f:
        json.dump(script_package, f, indent=4)

    # Thumbnail from title (topic) + script summary (Gemini)
    script_summary = " ".join(s.get("narration", "") for s in scenes)[:400]
    thumbnail_path = "assets/output/thumbnail.png"
    generate_thumbnail(topic, script_summary, thumbnail_path)
    print("Thumbnail created:", thumbnail_path)

    all_audio_paths = []

    for scene in scenes:
        scene_number = scene["scene"]
        narration = scene["narration"]

        print(f"Processing Scene {scene_number}")

        # Generate voice per scene
        audio_path = f"assets/audio/scene_{scene_number}.mp3"
        asyncio.run(generate_voice(narration, audio_path))
        all_audio_paths.append(audio_path)

    # Step 1: Merge audio first (so we know duration for video merge)
    print("Merging audio...")
    final_audio_path = "assets/output/final_audio.mp3"
    concatenate_audio(all_audio_paths, final_audio_path)
    print("Audio merged successfully.")

    # Word-level subtitles from audio
    ass_path = "assets/output/subtitles.ass"
    generate_word_level_ass(final_audio_path, ass_path)
    print("Subtitles generated:", ass_path)

    # Determine audio duration and fetch visuals until total video length >= audio length
    audio_duration = get_media_duration_seconds(final_audio_path)
    if audio_duration <= 0:
        raise RuntimeError("Unable to determine final audio duration.")

    print("Fetching visuals sized to audio timeline...")
    all_video_paths = fetch_visuals_for_scenes(
        scenes,
        target_duration=audio_duration,
        clips_per_scene=1,
    )
    if not all_video_paths:
        raise RuntimeError("Failed to fetch visuals for the generated script.")

    # Step 2: Merge videos only (concat clips; loop if needed to match audio length)
    print("Merging videos...")
    merged_video_path = "assets/output/merged_visuals.mp4"
    merge_videos(all_video_paths, final_audio_path, merged_video_path)

    # Step 3: Put audio on video and burn subtitles (one clean mux)
    print("Muxing video + audio + subtitles...")
    output_path = "assets/output/final_video.mp4"
    mux_video_audio_subs(merged_video_path, final_audio_path, output_path, subtitle_ass_path=ass_path)

    if os.path.exists(output_path):
        print("Done. Video created:", output_path)
        cleanup_intermediate_assets()
        print("Cleaned up scripts, audio, and visuals; only output folder retained.")
        return {
            "video_path": output_path,
            "thumbnail_path": thumbnail_path,
            "title": script_package.get("title"),
            "description": script_package.get("description"),
            "keywords": script_package.get("keywords", []),
        }
    else:
        print("Video creation failed.")
        raise RuntimeError("Video creation failed.")


if __name__ == "__main__":
    topic = sys.argv[1]
    main(topic)
