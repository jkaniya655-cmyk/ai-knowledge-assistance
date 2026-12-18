import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

_client = None  # created once, then reused


def get_client():
    """Creates the Gemini client once and reuses it."""
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("API key not found. Add GEMINI_API_KEY to the .env file.")
        _client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=60000),
        )
    return _client


def with_retry(fn, tries=5):
    """Runs fn. If Gemini is busy (503 or 429), waits and tries again."""
    for attempt in range(tries):
        try:
            return fn()
        except Exception as error:
            busy = any(code in str(error) for code in ("503", "429", "UNAVAILABLE"))
            if attempt == tries - 1 or not busy:
                raise
            time.sleep(2 ** attempt * 2)