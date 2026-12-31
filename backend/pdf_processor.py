import io
from pathlib import Path
import re
import pymupdf
from pypdf import PdfReader

try:
    import pymupdf4llm
except ImportError:  # pragma: no cover
    pymupdf4llm = None


def get_page_count(pdf_bytes: bytes) -> int:
    """Return total page count for raw PDF bytes."""
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    try:
        return len(doc)
    finally:
        doc.close()


def extract_pages(pdf_bytes: bytes, mode: str = "text") -> list[dict]:
    """Extract page-indexed text or Markdown from PDF bytes."""
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    pages: list[dict] = []
    try:
        if mode == "markdown" and pymupdf4llm is not None:
            for idx in range(len(doc)):
                md = pymupdf4llm.to_markdown(doc, pages=[idx]).strip()
                pages.append({"page": idx + 1, "text": md, "mode": "markdown"})
        else:
            for idx, page in enumerate(doc, start=1):
                pages.append({"page": idx, "text": page.get_text("text"), "mode": "text"})
    finally:
        doc.close()
    return pages


def _split_page_text(text: str, chunk_size: int = 800, overlap: int = 150) -> list[str]:
    """Split a single page's text into overlapping chunks (~800 chars, 150 overlap)."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []

    chunks: list[str] = []
    start = 0
    step_floor = max(1, chunk_size - overlap)

    while start < len(cleaned):
        end = min(len(cleaned), start + chunk_size)
        if end < len(cleaned):
            space_pos = cleaned.rfind(" ", start + chunk_size // 2, end)
            if space_pos > start:
                end = space_pos

        snippet = cleaned[start:end].strip()
        if snippet:
            chunks.append(snippet)

        if end >= len(cleaned):
            break
        start = max(start + 1, end - overlap) if end - overlap > start else start + step_floor

    return chunks


def extract_and_chunk(
    file,
    chunk_size: int = 800,
    overlap: int = 150,
    source_name: str | None = None,
) -> list[dict]:
    """
    Extract text page-by-page using pypdf and split each page into ~800-char chunks
    with 150-char overlap. Chunks never span across pages.

    Returns a list of {"text": str, "page": int, "source": str} (1-indexed pages).
    """
    if isinstance(file, (str, Path)):
        source = source_name or Path(file).name
        reader = PdfReader(str(file))
    elif isinstance(file, bytes):
        source = source_name or "document.pdf"
        reader = PdfReader(io.BytesIO(file))
    else:
        source = source_name or getattr(file, "name", "document.pdf")
        if hasattr(file, "seek"):
            file.seek(0)
        reader = PdfReader(file)

    all_chunks: list[dict] = []
    for page_num, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        for snippet in _split_page_text(page_text, chunk_size=chunk_size, overlap=overlap):
            all_chunks.append(
                {
                    "text": snippet,
                    "page": page_num,
                    "source": source,
                }
            )

    return all_chunks


__all__ = ["extract_and_chunk", "get_page_count", "extract_pages"]
