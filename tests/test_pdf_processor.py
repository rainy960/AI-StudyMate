import io
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pymupdf
from backend.pdf_processor import extract_and_chunk


def run_test() -> None:
    # Build a 2-page PDF with ~1,440 chars per page
    doc = pymupdf.open()
    p1 = doc.new_page()
    p1.insert_text((50, 50), ("PageOneWord " * 120).strip())
    p2 = doc.new_page()
    p2.insert_text((50, 50), ("PageTwoWord " * 120).strip())
    pdf_bytes = doc.tobytes()
    doc.close()

    chunks = extract_and_chunk(io.BytesIO(pdf_bytes), source_name="sample_notes.pdf")
    assert len(chunks) >= 3, "Expected at least 3 chunks"

    # Verify no chunk ever spans two pages
    for c in chunks:
        assert not ("PageOneWord" in c["text"] and "PageTwoWord" in c["text"])

    for i, c in enumerate(chunks[:3], start=1):
        print(
            f"Chunk {i} | Page {c['page']} | Source: {c['source']} "
            f"| Length: {len(c['text'])} | Preview: {c['text'][:60]}..."
        )

    # Verify empty/scanned PDF returns 0 chunks
    empty_doc = pymupdf.open()
    empty_doc.new_page()
    empty_bytes = empty_doc.tobytes()
    empty_doc.close()
    empty_chunks = extract_and_chunk(io.BytesIO(empty_bytes), source_name="empty.pdf")
    assert empty_chunks == []
    print("Empty PDF check passed: 0 chunks returned.")


if __name__ == "__main__":
    run_test()
