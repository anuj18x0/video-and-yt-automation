"""
Generate thumbnail from title + script using Vertex AI Gemini (gemini-2.5-flash-image).
No Pillow; Gemini only. Keeps prompt short to stay within token limits.
"""
import os
from dotenv import load_dotenv
import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig

load_dotenv()
PROJECT_ID = os.getenv("PROJECT_ID")
LOCATION = os.getenv("LOCATION")

# Short prompt = fewer tokens. Max ~100 chars.
MAX_PROMPT_CHARS = 100


def _build_short_prompt(title: str, script_summary: str) -> str:
    """One concise phrase for Gemini image generation."""
    title = (title or "Video").strip()
    first_line = (script_summary or "").strip().split(".")[0].strip()[:60]
    if first_line:
        prompt = f"Generate an image for a YouTube thumbnail. Topic: {title}. {first_line}. 16:9, eye-catching, professional."
    else:
        prompt = f"Generate an image for a YouTube thumbnail. Topic: {title}. Professional, clean, 16:9."
    return prompt[:MAX_PROMPT_CHARS].rstrip()


def generate_thumbnail(title: str, script_summary: str, output_path: str) -> str:
    """
    Generate thumbnail with Vertex AI Gemini (gemini-2.5-flash-image).
    Writes image bytes from the first response part that has inline_data.
    Raises if PROJECT_ID/LOCATION are missing or generation fails.
    """
    if not PROJECT_ID or not LOCATION:
        raise ValueError("PROJECT_ID and LOCATION must be set in .env for thumbnail generation.")

    vertexai.init(project=PROJECT_ID, location=LOCATION)
    model = GenerativeModel("gemini-2.5-flash-image")
    prompt = _build_short_prompt(title, script_summary)

    config = GenerationConfig(
        response_modalities=[GenerationConfig.Modality.TEXT, GenerationConfig.Modality.IMAGE],
    )
    response = model.generate_content(prompt, generation_config=config)

    if not response.candidates:
        raise RuntimeError("Gemini returned no candidates for thumbnail (e.g. blocked or empty).")

    for part in response.candidates[0].content.parts:
        if part._raw_part._pb.WhichOneof("data") == "inline_data":
            data = part.inline_data.data
            if data:
                os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
                with open(output_path, "wb") as f:
                    f.write(data)
                return output_path

    raise RuntimeError("Gemini did not return an image in the thumbnail response.")
