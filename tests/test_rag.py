import io
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pymupdf
from backend.pdf_processor import extract_and_chunk
from backend.rag import NOT_FOUND_MESSAGE, answer
from backend.vector_store import build_index, make_doc_id


def run_test() -> None:
    doc = pymupdf.open()
    p1 = doc.new_page()
    p1.insert_text((50, 50), "Photosynthesis occurs in chloroplasts where chlorophyll absorbs sunlight to convert CO2 and water into glucose.")
    p2 = doc.new_page()
    p2.insert_text((50, 50), "Newton's Second Law states that force equals mass multiplied by acceleration (F = m * a).")
    p3 = doc.new_page()
    p3.insert_text((50, 50), "SQLite is a lightweight file-based relational database that supports ACID transactions.")
    pdf_bytes = doc.tobytes()
    doc.close()

    doc_id = make_doc_id(pdf_bytes)
    chunks = extract_and_chunk(io.BytesIO(pdf_bytes), source_name="study_notes.pdf")
    build_index(chunks, doc_id)

    in_pdf_questions = [
        "Where does photosynthesis occur?",
        "What is the formula for Newton's Second Law?",
        "What kind of database is SQLite?",
    ]
    out_of_pdf_questions = [
        "Who won the 2022 FIFA World Cup?",
        "What is the boiling point of liquid nitrogen?",
        "How do you configure a Kubernetes Ingress controller?",
    ]

    print("=== IN-PDF QUESTIONS ===")
    for q in in_pdf_questions:
        res = answer(q, doc_id)
        print(f"Q: {q}\nA: {res}\n")
        assert res != NOT_FOUND_MESSAGE
        assert "page" in res.lower()

    print("=== OUT-OF-PDF QUESTIONS ===")
    for q in out_of_pdf_questions:
        res = answer(q, doc_id)
        print(f"Q: {q}\nA: {res}\n")
        assert res == NOT_FOUND_MESSAGE, f"Expected exact fallback, got: {res!r}"

    print("All 3 in-PDF and 3 out-of-PDF RAG checks passed!")


if __name__ == "__main__":
    run_test()
