import pymupdf
import streamlit as st

try:
    import pymupdf4llm
except ImportError:  # pragma: no cover
    pymupdf4llm = None


@st.cache_data(show_spinner=False, max_entries=16)
def _cached_page_count(pdf_bytes: bytes) -> int:
    pdf_document = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    try:
        return len(pdf_document)
    finally:
        pdf_document.close()


def get_pdf_page_count(pdf_file) -> int:
    """Return total number of pages in an uploaded PDF file (cached)."""
    return _cached_page_count(pdf_file.getvalue())


@st.cache_data(show_spinner=False, max_entries=16)
def _cached_extract(
    pdf_bytes: bytes,
    mode: str,
    start_page: int | None,
    end_page: int | None,
) -> list[dict]:
    pdf_document = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    total_pages = len(pdf_document)

    first = max(1, start_page or 1)
    last = min(total_pages, end_page or total_pages)
    if first > last:
        first, last = last, first

    extracted_data: list[dict] = []

    try:
        if mode == "markdown" and pymupdf4llm is not None:
            for page_number in range(first, last + 1):
                md_text = pymupdf4llm.to_markdown(
                    pdf_document,
                    pages=[page_number - 1],
                )
                extracted_data.append({
                    "page": page_number,
                    "text": md_text.strip(),
                    "mode": "markdown",
                })
        else:
            for page_number in range(first, last + 1):
                page = pdf_document[page_number - 1]
                text = page.get_text("text")
                extracted_data.append({
                    "page": page_number,
                    "text": text,
                    "mode": "text",
                })
    finally:
        pdf_document.close()

    return extracted_data


def extract_text_from_pdf(
    pdf_file,
    mode: str = "text",
    start_page: int | None = None,
    end_page: int | None = None,
) -> list[dict]:
    """Extract text or Markdown page-by-page from an uploaded PDF (cached)."""
    return _cached_extract(pdf_file.getvalue(), mode, start_page, end_page)
