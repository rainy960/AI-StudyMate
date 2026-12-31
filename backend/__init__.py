from backend.config import Settings, get_settings
from backend.db import get_progress_summary, init_db, save_quiz_attempt
from backend.exporters import export_as_json, export_as_markdown, export_as_txt
from backend.llm import format_context, generate, parse_json_list
from backend.pdf_processor import extract_and_chunk, extract_pages, get_page_count
from backend.quiz import generate_flashcards, generate_mcq_quiz
from backend.rag import NOT_FOUND_MESSAGE, answer, ask_with_rag, explain_with_rag
from backend.summary import generate_study_content, summarize_pages
from backend.vector_store import build_index, get_embedding_model, make_doc_id, search

__all__ = [
    "Settings",
    "get_settings",
    "get_page_count",
    "extract_pages",
    "extract_and_chunk",
    "get_embedding_model",
    "make_doc_id",
    "build_index",
    "search",
    "generate",
    "format_context",
    "parse_json_list",
    "NOT_FOUND_MESSAGE",
    "answer",
    "ask_with_rag",
    "explain_with_rag",
    "summarize_pages",
    "generate_study_content",
    "generate_mcq_quiz",
    "generate_flashcards",
    "init_db",
    "save_quiz_attempt",
    "get_progress_summary",
    "export_as_txt",
    "export_as_markdown",
    "export_as_json",
]
