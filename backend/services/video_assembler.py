"""
Video pipeline in three steps: (1) merge videos, (2) merge audio, (3) mux video + audio + subtitles.
"""
import subprocess
import os
import json


def get_media_duration_seconds(path: str) -> float:
    """Get duration in seconds via ffprobe. Returns 0 if probe fails."""
    path_abs = os.path.abspath(path)
    if not os.path.isfile(path_abs):
        return 0.0
    try:
        out = subprocess.run(
            [
                "ffprobe",
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                path_abs,
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )
        data = json.loads(out.stdout or "{}")
        return float(data.get("format", {}).get("duration", 0) or 0)
    except (subprocess.CalledProcessError, json.JSONDecodeError, ValueError, FileNotFoundError):
        return 0.0


def merge_videos(video_paths, audio_path, merged_output_path):
    """
    Step 1: Merge all video clips into one file (concat).
    Loops the clip list if needed so total video length >= audio length.
    """
    if not video_paths:
        raise ValueError("No video clips to merge.")
    list_file_path = os.path.abspath("assets/visuals/list.txt")
    merged_abs = os.path.abspath(merged_output_path)
    os.makedirs(os.path.dirname(merged_abs) or ".", exist_ok=True)
    target_duration = get_media_duration_seconds(audio_path)
    target_duration = max(1.0, min(120.0, target_duration))

    clip_durations = [get_media_duration_seconds(p) for p in video_paths]
    total = sum(clip_durations)
    extended = list(video_paths)
    loops = 0
    while total < target_duration and loops < 50:
        loops += 1
        for i, p in enumerate(video_paths):
            extended.append(p)
            d = clip_durations[i] if i < len(clip_durations) else get_media_duration_seconds(p)
            total += d
            if total >= target_duration:
                break
        if total <= 0:
            break

    with open(list_file_path, "w") as f:
        for path in extended:
            f.write(f"file '{os.path.abspath(path)}'\n")

    subprocess.run([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", list_file_path,
        "-c", "copy",
        merged_abs,
    ], check=True)


def concatenate_audio(audio_paths, output_audio_path):
    """Step 2: Merge all audio clips into one file (concat)."""
    list_file_path = os.path.abspath("assets/audio/audio_list.txt")
    out_abs = os.path.abspath(output_audio_path)
    os.makedirs(os.path.dirname(out_abs) or ".", exist_ok=True)
    with open(list_file_path, "w") as f:
        for path in audio_paths:
            f.write(f"file '{os.path.abspath(path)}'\n")
    subprocess.run([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", list_file_path,
        "-c", "copy",
        out_abs,
    ], check=True)


def mux_video_audio_subs(merged_video_path, audio_path, output_path, subtitle_ass_path=None):
    """
    Step 3: Put audio on the merged video and burn subtitles.
    Output duration = audio duration so video and audio stay in sync.
    """
    video_abs = os.path.abspath(merged_video_path)
    audio_abs = os.path.abspath(audio_path)
    output_abs = os.path.abspath(output_path)
    duration = get_media_duration_seconds(audio_abs)
    if duration <= 0:
        duration = 120.0
    duration = min(120.0, duration)

    cmd = [
        "ffmpeg", "-y",
        "-i", video_abs,
        "-i", audio_abs,
        "-t", str(duration),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:a", "aac",
    ]
    if subtitle_ass_path and os.path.exists(subtitle_ass_path):
        ass_abs = os.path.abspath(subtitle_ass_path)
        ass_escaped = ass_abs.replace("\\", "/").replace(":", "\\:")
        cmd.extend([
            "-vf", f"ass='{ass_escaped}',fps=30",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        ])
    else:
        cmd.extend(["-c:v", "copy"])
    cmd.append(output_abs)
    subprocess.run(cmd, check=True)
