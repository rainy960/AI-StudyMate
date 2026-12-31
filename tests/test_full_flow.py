import io
import pathlib
import sys
import tempfile

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pymupdf
import backend.db as db
from backend.pdf_processor import extract_and_chunk, extract_pages
from backend.quiz import generate_mcq_quiz
from backend.rag import NOT_FOUND_MESSAGE, answer
from backend.summary import summarize_pages
from backend.vector_store import build_index, make_doc_id


def _make_pdf(text: str) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((50, 50), text)
    data = doc.tobytes()
    doc.close()
    return data


def run_full_flow() -> None:
    db.DB_PATH = pathlib.Path(tempfile.mkdtemp()) / "studymate_test.db"
    db.init_db()

    # 1. Upload PDF 1
    pdf1_bytes = _make_pdf(
        "Photosynthesis takes place inside plant chloroplasts using chlorophyll to convert sunlight into glucose."
    )
    doc_id_1 = make_doc_id(pdf1_bytes)
    pages_1 = extract_pages(pdf1_bytes)
    chunks_1 = extract_and_chunk(io.BytesIO(pdf1_bytes), source_name="biology.pdf")
    build_index(chunks_1, doc_id_1)
    assert len(chunks_1) >= 1

    # 2. In-PDF Question
    ans_in = answer("Where does photosynthesis take place?", doc_id_1)
    print("1_IN_PDF_QA:", ans_in)
    assert "chloroplast" in ans_in.lower() and "page" in ans_in.lower()

    # 3. Out-of-notes Question
    ans_out = answer("What is the capital of France?", doc_id_1)
    print("2_OUT_OF_PDF_QA:", ans_out)
    assert ans_out == NOT_FOUND_MESSAGE

    # 4. Summary
    summary_1 = summarize_pages(pages_1, filename="biology.pdf")
    print("3_SUMMARY_OK:", "## Overview" in summary_1 and "## Key Points" in summary_1)
    assert "## Overview" in summary_1

    # 5. Quiz + Save to SQLite
    quiz_1 = generate_mcq_quiz(pages_1, filename="biology.pdf", num_questions=2)
    assert len(quiz_1) >= 1
    db.save_quiz_attempt(
        "biology.pdf",
        [
            {"topic": quiz_1[0]["topic"], "is_correct": False},
        ],
    )

    # 6. Dashboard
    prog = db.get_progress_summary()
    print("4_DASHBOARD:", prog["total_quizzes"], prog["avg_score"], prog["weak_topics"])
    assert prog["total_quizzes"] == 1

    # 7. Upload Second PDF & Verify Isolation (no PDF 1 leakage)
    pdf2_bytes = _make_pdf(
        "SQLite is a serverless relational database engine that stores data in a single local file."
    )
    doc_id_2 = make_doc_id(pdf2_bytes)
    assert doc_id_2 != doc_id_1
    chunks_2 = extract_and_chunk(io.BytesIO(pdf2_bytes), source_name="databases.pdf")
    build_index(chunks_2, doc_id_2)

    cross_check = answer("Where does photosynthesis take place?", doc_id_2)
    print("5_ISOLATION_CHECK:", cross_check)
    assert cross_check == NOT_FOUND_MESSAGE, f"Leaked PDF 1 data into PDF 2: {cross_check}"

    pdf2_ans = answer("What kind of database is SQLite?", doc_id_2)
    print("6_PDF2_QA:", pdf2_ans)
    assert "relational" in pdf2_ans.lower() and "page" in pdf2_ans.lower()

    print("FULL FLOW PASSED!")


if __name__ == "__main__":
    run_full_flow()
