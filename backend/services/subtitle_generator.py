"""
Generate word-level ASS subtitles (karaoke-style) from audio using faster-whisper (free, local).
"""
import os


def _format_ass_time(seconds: float) -> str:
    """Convert seconds to ASS time: H:MM:SS.cc"""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def generate_word_level_ass(audio_path: str, output_ass_path: str) -> str:
    """
    Transcribe audio with faster_whisper, get word timestamps, write ASS with karaoke ({\kf}).
    Returns output_ass_path.
    """
    from faster_whisper import WhisperModel

    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_path, word_timestamps=True)

    # Collect all words with start/end
    words = []
    for seg in segments:
        if seg.words:
            for w in seg.words:
                word_text = (w.word or "").strip()
                if word_text:
                    words.append((w.start or 0, w.end or 0, word_text))

    if not words:
        # No words detected: write empty ASS so ffmpeg doesn't fail
        with open(output_ass_path, "w", encoding="utf-8") as f:
            f.write("[Script Info]\nTitle:\nScriptType: v4.00+\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Arial,22,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,1,1,2,60,60,72,1\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n")
        return output_ass_path

    # Build ASS content: karaoke = one line per "phrase" (group of words), each word with {\kf<centiseconds>}
    script_info = "[Script Info]\nTitle:\nScriptType: v4.00+\n\n"
    # Small subtitle bar at bottom: font 22, Alignment=2 (bottom center), MarginV=72, thin outline
    styles = (
        "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Default,Arial,22,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,1,1,2,60,60,72,1\n"
        "Style: Highlight,Arial,22,&H0000FFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,1,1,2,60,60,72,1\n\n"
    )
    events = "[Events]\nFormat: Layer, Start, End, Style, Text\n"

    # Group words into lines: ~5–8 words or ~4 sec per line to keep readability
    line_duration_max = 4.0
    line_words_max = 8
    i = 0
    while i < len(words):
        line_words = []
        line_start = words[i][0]
        line_end = words[i][1]
        j = i
        while j < len(words) and (words[j][1] - line_start) <= line_duration_max and len(line_words) < line_words_max:
            line_words.append(words[j])
            line_end = words[j][1]
            j += 1
        if not line_words:
            line_words.append(words[i])
            line_end = words[i][1]
            i += 1
        else:
            i = j

        start_str = _format_ass_time(line_start)
        end_str = _format_ass_time(line_end)
        # Karaoke: {\kf<centiseconds>}word
        karaoke_parts = []
        for s, e, w in line_words:
            cs = max(1, int((e - s) * 100))
            karaoke_parts.append(f"{{\\kf{cs}}}{w}")
        text = " ".join(karaoke_parts)
        events += f"Dialogue: 0,{start_str},{end_str},Default,{text}\n"

    os.makedirs(os.path.dirname(output_ass_path) or ".", exist_ok=True)
    with open(output_ass_path, "w", encoding="utf-8") as f:
        f.write(script_info + styles + events)
    return output_ass_path
