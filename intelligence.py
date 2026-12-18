
import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
MAX_CHARS = 30000


def get_client():
    """Create and return Gemini API client."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found. Check your task3/.env file."
        )

    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=60000),
    )


def with_retry(func, retries=3):
    """Retry API requests if they fail."""

    last_error = None

    for attempt in range(retries):
        try:
            return func()

        except Exception as error:
            last_error = error

            if attempt == retries - 1:
                raise last_error


def analyze_document(text):
    """Send document text to Gemini and return structured JSON."""

    if not isinstance(text, str):
        raise TypeError("Document text must be a string.")

    text = text[:MAX_CHARS]

    prompt = f"""
You are a document analysis assistant.

Read the document below and reply with ONLY valid JSON,
using exactly these keys:

{{
    "document_type": "what kind of document this is",
    "summary": "a clear summary in 3 to 5 sentences",
    "key_points": ["up to 5 short bullet points"],
    "people": ["names of people mentioned"],
    "organizations": ["names of companies or institutions"],
    "dates": ["important dates, with what each date is for"],
    "amounts": ["money amounts or numbers, with what they are for"],
    "action_items": ["things the reader must do"]
}}

Rules:
- Use ONLY information found in the document.
- Do not guess or invent anything.
- If a list has nothing to report, use an empty list [].
- Return valid JSON only.

DOCUMENT:
{text}
"""

    client = get_client()

    response = with_retry(
        lambda: client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.2,
            ),
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    try:
        result = json.loads(response.text)
    except json.JSONDecodeError as error:
        raise ValueError(
            "Gemini returned invalid JSON."
        ) from error

    return result
