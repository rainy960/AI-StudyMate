import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"


@dataclass(frozen=True)
class Settings:
    """Application settings loaded from .env and environment variables."""

    gemini_api_key: str
    groq_api_key: str
    gemini_model: str
    groq_model: str
    llm_provider: str
    hf_embedding_model: str
    chroma_dir: Path
    sqlite_db_path: Path


def _read_secret(key: str, default: str = "") -> str:
    val = (os.getenv(key) or "").strip()
    if val:
        return val
    try:
        import streamlit as st

        secret_val = str(st.secrets.get(key, "")).strip()
        if secret_val:
            return secret_val
    except Exception:
        pass
    return default


def get_settings() -> Settings:
    """Reload .env and return current Settings."""
    load_dotenv(ENV_PATH, override=True)

    gemini_key = _read_secret("GEMINI_API_KEY")
    groq_key = _read_secret("GROQ_API_KEY")

    default_provider = "gemini" if gemini_key else ("groq" if groq_key else "gemini")
    provider = _read_secret("LLM_PROVIDER", default_provider).lower()

    return Settings(
        gemini_api_key=gemini_key,
        groq_api_key=groq_key,
        gemini_model=_read_secret("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        groq_model=_read_secret("GROQ_MODEL", "llama-3.3-70b-versatile"),
        llm_provider=provider,
        hf_embedding_model=_read_secret(
            "HF_EMBEDDING_MODEL", "all-MiniLM-L6-v2"
        ),
        chroma_dir=BASE_DIR / _read_secret("CHROMA_DIR", "chroma_db"),
        sqlite_db_path=BASE_DIR / _read_secret("SQLITE_DB_PATH", "studymate.db"),
    )
