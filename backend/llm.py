import json
import re
import time
from functools import lru_cache

from backend.config import get_settings


@lru_cache(maxsize=4)
def _get_groq_client(api_key: str):
    from groq import Groq

    return Groq(api_key=api_key)


@lru_cache(maxsize=4)
def _get_gemini_client(api_key: str):
    from google import genai

    return genai.Client(api_key=api_key)

GEMINI_FALLBACKS = ("gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-2.5-flash")
GROQ_FALLBACKS = ("llama-3.3-70b-versatile", "llama-3.1-8b-instant")


def _is_retryable_error(exc: Exception) -> bool:
    msg = str(exc).upper()
    return any(
        token in msg
        for token in ("429", "503", "RATE LIMIT", "RATELIMIT", "RESOURCE_EXHAUSTED", "UNAVAILABLE", "OVERLOADED")
    )


def _is_auth_error(exc: Exception) -> bool:
    msg = str(exc).upper()
    return any(token in msg for token in ("401", "403", "API_KEY_INVALID", "INVALID API KEY", "UNAUTHORIZED"))


def generate(system_prompt: str, user_prompt: str) -> str:
    """
    Generate a response from Gemini or Groq using API key and model name from .env.
    Handles API errors and rate limits with short exponential backoff and model fallback.
    """
    settings = get_settings()
    provider = settings.llm_provider.lower()

    if provider == "groq":
        if not settings.groq_api_key:
            raise ValueError("GROQ_API_KEY is missing in .env.")
        client = _get_groq_client(settings.groq_api_key)
        candidates = list(dict.fromkeys([settings.groq_model, *GROQ_FALLBACKS]))
        last_err: Exception | None = None

        for model_name in candidates:
            for attempt in range(2):
                try:
                    resp = client.chat.completions.create(
                        model=model_name,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        temperature=0.1,
                    )
                    return (resp.choices[0].message.content or "").strip()
                except Exception as exc:
                    last_err = exc
                    if _is_auth_error(exc):
                        raise RuntimeError("Invalid GROQ_API_KEY. Please check your .env file.") from exc
                    if not _is_retryable_error(exc):
                        raise RuntimeError(f"Groq API error: {exc}") from exc
                    if attempt == 0:
                        time.sleep(1.5)
        raise RuntimeError(f"Groq rate limit or service unavailable. Please try again shortly. ({last_err})")

    # Default: Gemini
    if not settings.gemini_api_key:
        if settings.groq_api_key:
            # Auto-fallback to Groq if only GROQ_API_KEY is set
            client = _get_groq_client(settings.groq_api_key)
            resp = client.chat.completions.create(
                model=settings.groq_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.1,
            )
            return (resp.choices[0].message.content or "").strip()
        raise ValueError("GEMINI_API_KEY (or GROQ_API_KEY) is missing in .env.")

    from google.genai import types

    client = _get_gemini_client(settings.gemini_api_key)
    candidates = list(dict.fromkeys([settings.gemini_model, *GEMINI_FALLBACKS]))
    last_err = None

    for model_name in candidates:
        for attempt in range(2):
            try:
                resp = client.models.generate_content(
                    model=model_name,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=0.1,
                    ),
                )
                return (resp.text or "").strip()
            except Exception as exc:
                last_err = exc
                if _is_auth_error(exc):
                    raise RuntimeError("Invalid GEMINI_API_KEY. Please check your .env file.") from exc
                if not _is_retryable_error(exc):
                    raise RuntimeError(f"Gemini API error: {exc}") from exc
                if attempt == 0:
                    time.sleep(1.5)

    raise RuntimeError(f"Gemini rate limit or service unavailable. Please try again shortly. ({last_err})")


def format_context(pages: list[dict], filename: str = "document.pdf", max_chars: int = 90_000) -> str:
    """Format page-indexed text into a bounded prompt context."""
    blocks = [f"[{filename} — Page {p['page']}]\n{p['text']}" for p in pages]
    return "\n\n".join(blocks)[:max_chars]


def parse_json_list(raw: str) -> list[dict]:
    """Extract and parse a JSON array of objects from an LLM response."""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE)
    match = re.search(r"\[.*\]", cleaned, flags=re.DOTALL)
    if match:
        cleaned = match.group(0)
    data = json.loads(cleaned)
    return [item for item in data if isinstance(item, dict)] if isinstance(data, list) else []


__all__ = ["generate", "format_context", "parse_json_list"]
