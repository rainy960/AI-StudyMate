import os
from pathlib import Path
import time
import numpy as np
from dotenv import load_dotenv

try:
    from google import genai
except ImportError:  # pragma: no cover
    genai = None

from utils.local_ai import (
    generate_flashcards,
    generate_interactive_quiz,
    local_answer_question,
    local_explain_concept,
    local_run_study_tool,
)
from utils.vector_store import LocalVectorStore, chunk_pages

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(ENV_FILE)

DEFAULT_MODEL = "gemini-3.5-flash-lite"
FALLBACK_MODELS = ("gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-2.5-flash")
EMBED_MODEL = "gemini-embedding-001"
MAX_CONTEXT_CHARS = 90_000

STUDY_PROMPTS = {
    "Summarize PDF": (
        "Provide a clear, topic-wise summary and quick revision points for this document. "
        "Cite exact source file names and page numbers like [filename — Page X]."
    ),
    "Key Points & Formulas": (
        "Extract the most important key points, definitions, rules, and formulas from this document "
        "as concise bullet points. Cite exact source file names and page numbers like [filename — Page X]."
    ),
    "Flashcards": (
        "Create 8 to 12 study flashcards from this document in Q&A format "
        "(**Q:** ... / **A:** ...) with [filename — Page X] citations."
    ),
    "Short-Answer Questions": (
        "Create 5 short-answer practice questions with concise model answers and explanations "
        "strictly from this document. Cite [filename — Page X]."
    ),
}


def resolve_api_key(override_key: str | None = None) -> str:
    """Return user-provided API key or fall back to GEMINI_API_KEY in environment."""
    if override_key and override_key.strip():
        return override_key.strip()
    return (os.getenv("GEMINI_API_KEY") or "").strip()


def has_api_key(override_key: str | None = None) -> bool:
    """Check whether a Gemini API key is configured and SDK is available."""
    return genai is not None and bool(resolve_api_key(override_key))


def save_api_key_locally(api_key: str) -> None:
    """Persist GEMINI_API_KEY to local .env and update current process environment."""
    cleaned = api_key.strip()
    if not cleaned:
        return
    lines = ENV_FILE.read_text(encoding="utf-8").splitlines() if ENV_FILE.exists() else []
    updated = False
    new_lines: list[str] = []
    for line in lines:
        if line.strip().startswith("GEMINI_API_KEY="):
            new_lines.append(f"GEMINI_API_KEY={cleaned}")
            updated = True
        else:
            new_lines.append(line)
    if not updated:
        new_lines.append(f"GEMINI_API_KEY={cleaned}")
    ENV_FILE.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    os.environ["GEMINI_API_KEY"] = cleaned


def clear_api_key_locally() -> None:
    """Remove GEMINI_API_KEY from current process environment and local .env."""
    os.environ.pop("GEMINI_API_KEY", None)
    if ENV_FILE.exists():
        lines = [
            ln for ln in ENV_FILE.read_text(encoding="utf-8").splitlines()
            if not ln.strip().startswith("GEMINI_API_KEY=")
        ]
        if lines:
            ENV_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
        else:
            ENV_FILE.unlink(missing_ok=True)


def _is_transient_error(exc: Exception) -> bool:
    msg = str(exc).upper()
    return any(
        token in msg
        for token in ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "HIGH DEMAND", "OVERLOADED")
    )


def _generate_with_fallback(client, prompt: str, primary_model: str = DEFAULT_MODEL) -> str:
    candidates = list(dict.fromkeys([primary_model, *FALLBACK_MODELS]))
    last_error: Exception | None = None
    for model_name in candidates:
        for attempt in range(2):
            try:
                response = client.models.generate_content(model=model_name, contents=prompt)
                return response.text or "No response generated."
            except Exception as exc:
                last_error = exc
                if not _is_transient_error(exc):
                    raise
                if attempt == 0:
                    time.sleep(1.0)
    raise RuntimeError(f"Gemini temporarily unavailable: {last_error}")


def _embed_texts(client, texts: list[str]) -> np.ndarray | None:
    """Generate dense embeddings via Gemini Embedding API; return None on failure."""
    try:
        resp = client.models.embed_content(model=EMBED_MODEL, contents=texts)
        vectors = [emb.values for emb in resp.embeddings]
        return np.array(vectors, dtype=np.float32)
    except Exception:
        return None


def _retrieve_chunks_for_gemini(
    client,
    pages: list[dict],
    query: str,
    filename: str,
    docs_map: dict[str, list[dict]] | None = None,
    top_k: int = 5,
) -> list[dict]:
    """Build a FAISS index (dense Gemini embeddings when available, else TF-IDF) and search."""
    all_chunks: list[dict] = []
    if docs_map:
        for fname, doc_pages in docs_map.items():
            all_chunks.extend(chunk_pages(doc_pages, filename=fname))
    else:
        all_chunks = chunk_pages(pages, filename=filename)

    if not all_chunks:
        return []

    if len(all_chunks) <= 48:
        dense_mat = _embed_texts(client, [c["text"] for c in all_chunks])
        q_mat = _embed_texts(client, [query]) if dense_mat is not None else None
        if dense_mat is not None and q_mat is not None:
            store = LocalVectorStore(all_chunks, dense_matrix=dense_mat)
            return store.search(query, top_k=top_k, min_score=0.35, query_vector=q_mat[0])

    store = LocalVectorStore(all_chunks)
    return store.search(query, top_k=top_k, min_score=0.07)


def ask_pdf_question(
    pages: list[dict],
    question: str,
    filename: str = "document.pdf",
    docs_map: dict[str, list[dict]] | None = None,
    api_key: str | None = None,
) -> str:
    """Answer using optional Gemini + FAISS retrieval, or Built-in Local AI offline."""
    if not has_api_key(api_key):
        return local_answer_question(pages, question, filename=filename, docs_map=docs_map)

    try:
        client = genai.Client(api_key=resolve_api_key(api_key))
        hits = _retrieve_chunks_for_gemini(client, pages, question, filename, docs_map=docs_map)
        if not hits:
            return (
                "⚠️ **Information Unavailable:** The uploaded PDF(s) do not contain the answer to this question."
            )
        context = "\n\n".join(
            f"[{h['filename']} — Page {h['page']}]\n{h['text']}" for h in hits
        )
        prompt = (
            "You are AI StudyMate. Answer strictly from the retrieved passages below. "
            "Always cite [filename — Page X]. If the passages do not answer the question, "
            "state clearly that the information is unavailable in the uploaded document(s).\n\n"
            f"=== PASSAGES ===\n{context}\n\n=== QUESTION ===\n{question}"
        )
        return _generate_with_fallback(client, prompt)
    except Exception:
        return local_answer_question(pages, question, filename=filename, docs_map=docs_map)


def explain_pdf_concept(
    pages: list[dict],
    concept: str,
    filename: str = "document.pdf",
    docs_map: dict[str, list[dict]] | None = None,
    api_key: str | None = None,
) -> str:
    """Explain a concept simply with examples using optional Gemini or Local AI."""
    if not has_api_key(api_key):
        return local_explain_concept(pages, concept, filename=filename, docs_map=docs_map)

    try:
        client = genai.Client(api_key=resolve_api_key(api_key))
        hits = _retrieve_chunks_for_gemini(client, pages, concept, filename, docs_map=docs_map)
        if not hits:
            return (
                f"⚠️ **Information Unavailable:** The uploaded PDF(s) do not contain enough "
                f"information about **\"{concept}\"**."
            )
        context = "\n\n".join(
            f"[{h['filename']} — Page {h['page']}]\n{h['text']}" for h in hits
        )
        prompt = (
            f"Explain '{concept}' in simple, student-friendly language with an example, "
            "using ONLY the passages below. Cite [filename — Page X].\n\n"
            f"=== PASSAGES ===\n{context}"
        )
        return _generate_with_fallback(client, prompt)
    except Exception:
        return local_explain_concept(pages, concept, filename=filename, docs_map=docs_map)


def run_study_tool(
    pages: list[dict],
    tool_name: str,
    filename: str = "document.pdf",
    api_key: str | None = None,
) -> str:
    """Run a study tool using optional Gemini or Built-in Local AI offline."""
    if not has_api_key(api_key):
        return local_run_study_tool(pages, tool_name, filename=filename)

    instruction = STUDY_PROMPTS.get(tool_name)
    if not instruction:
        return local_run_study_tool(pages, tool_name, filename=filename)

    try:
        client = genai.Client(api_key=resolve_api_key(api_key))
        chunks = [f"[{filename} — Page {p['page']}]\n{p['text']}" for p in pages]
        doc_context = "\n\n".join(chunks)[:MAX_CONTEXT_CHARS]
        prompt = f"{instruction}\n\n=== DOCUMENT ===\n{doc_context}"
        return _generate_with_fallback(client, prompt)
    except Exception:
        return local_run_study_tool(pages, tool_name, filename=filename)


def create_interactive_quiz(
    pages: list[dict],
    filename: str = "document.pdf",
    num_questions: int = 5,
) -> list[dict]:
    """Generate structured MCQ objects for interactive quiz mode."""
    return generate_interactive_quiz(pages, filename=filename, num_questions=num_questions)


def create_flashcards(
    pages: list[dict],
    filename: str = "document.pdf",
    limit: int = 8,
) -> list[dict]:
    """Generate structured flashcard objects for interactive card UI."""
    return generate_flashcards(pages, filename=filename, limit=limit)
