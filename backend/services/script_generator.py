import vertexai
from vertexai.generative_models import GenerativeModel
from dotenv import load_dotenv
import os
import json
import re

load_dotenv()

PROJECT_ID = os.getenv("PROJECT_ID")
LOCATION = os.getenv("LOCATION")

def clean_json_response(text: str):
    """
    Cleans Gemini response to extract pure JSON.
    Handles ```json blocks and stray text.
    """
    raw = text.strip()

    # Remove markdown code fences if present
    if raw.startswith("```"):
        raw = re.sub(r"```[a-zA-Z]*", "", raw)
        raw = raw.replace("```", "").strip()

    return raw


def _normalize_keywords(value):
    if not value:
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    if isinstance(value, str):
        return [kw.strip() for kw in value.split(",") if kw.strip()]
    return []


def generate_script(topic):

    vertexai.init(project=PROJECT_ID, location=LOCATION)

    model = GenerativeModel("gemini-2.5-flash")

    prompt = f"""
Generate a concise YouTube-ready package about: {topic}

Return ONLY valid JSON in the exact structure:
{{
  "title": "A catchy, human title under 70 characters",
  "description": "1-2 engaging sentences (<= 500 characters)",
  "keywords": ["keyword1", "keyword2", ... up to 8 items],
  "scenes": [
    {{
      "scene": 1,
      "narration": "10-20 second narration",
      "visual_keywords": "comma separated visual cues"
    }}
  ]
}}

Constraints:
- 4 to 5 scenes total
- Overall duration under 2 minutes
- Narration under 250 words
- Keep tone friendly and informative

Return ONLY JSON.
"""

    response = model.generate_content(prompt)

    cleaned = clean_json_response(response.text)

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as e:
        print("JSON parsing failed. Raw output:\n", cleaned)
        raise e

    if isinstance(data, list):
        data = {
            "title": topic.strip()[:70] or "Untitled",
            "description": "",
            "keywords": [],
            "scenes": data,
        }

    data.setdefault("title", topic.strip()[:70] or "Untitled")
    data.setdefault("description", "")
    data.setdefault("scenes", [])
    data["keywords"] = _normalize_keywords(data.get("keywords"))

    return data