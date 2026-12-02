
from functools import lru_cache
from google import genai
from google.genai import types

from backend.settings import GEMINI_API_KEY, GEMINI_MODEL


@lru_cache(maxsize=1)
def get_gemini_client():

    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is missing from environment configuration."
        )

    return genai.Client(
        api_key=GEMINI_API_KEY,
        http_options=types.HttpOptions(timeout=60000)
    )


def generate_text(prompt: str):

    client = get_gemini_client()

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt
    )

    if not response.text or not response.text.strip():
        raise RuntimeError("Gemini returned an empty response.")

    return response.text.strip()
