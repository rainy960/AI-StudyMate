import io
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pymupdf
from backend.pdf_processor import extract_and_chunk
from backend.vector_store import build_index, make_doc_id, search


def run_test() -> None:
    doc = pymupdf.open()
    p1 = doc.new_page()
    p1.insert_text((50, 50), "Page 1 covers Photosynthesis and how chlorophyll absorbs sunlight in plant leaves.")
    p2 = doc.new_page()
    p2.insert_text((50, 50), "Page 2 explains Newton's Second Law of Motion where force equals mass times acceleration.")
    p3 = doc.new_page()
    p3.insert_text((50, 50), "Page 3 describes SQLite relational databases and primary key constraints.")
    pdf_bytes = doc.tobytes()
    doc.close()

    doc_id = make_doc_id(pdf_bytes)
    chunks = extract_and_chunk(io.BytesIO(pdf_bytes), source_name="science_notes.pdf")

    first_build = build_index(chunks, doc_id)
    second_build = build_index(chunks, doc_id)
    print(f"doc_id={doc_id[:12]}... | first_build={first_build} | second_build(skipped)={second_build}")

    for query, expected_page in [
        ("How do plant leaves absorb sunlight?", 1),
        ("What is Newton's Second Law?", 2),
        ("What is SQLite primary key?", 3),
    ]:
        hits = search(query, doc_id, k=4)
        top = hits[0]
        print(f"Query: {query!r} -> top page={top['page']} (expected={expected_page}), distance={top['distance']:.4f}")
        assert top["page"] == expected_page, f"Expected page {expected_page}, got {top['page']}"

    print("All vector_store page-matching checks passed!")


if __name__ == "__main__":
    run_test()
