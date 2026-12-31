# AI StudyMate

An interactive, source-backed **Document Q&A + Learning Companion** built with **Python, Streamlit, PyPDF/PyMuPDF, ChromaDB, HuggingFace Embeddings, Gemini/Groq LLMs, and SQLite**.

## Features
- **Document Preview & Export:** Page-indexed PDF viewer with keyword highlighting, page jump chips, and `.md`, `.txt`, and `.json` exports.
- **Grounded Chat Q&A (`RAG`):** Retrieves top matching chunks from persistent **ChromaDB** (`all-MiniLM-L6-v2` embeddings) and answers strictly from uploaded notes with source page citations (or returns `"Sorry, this is not in the uploaded notes."`).
- **Batched Summaries & Study Tools:** Full-PDF batched summarization (`Overview`, `Key Points`, `Important Terms`), `Flashcards`, `Short Q&A`, and plain-language concept explanations.
- **Interactive MCQ Quiz:** Validated JSON quiz generation with no preselected options, instant grading, explanations, page numbers, and duplicate-submit protection.
- **Progress Dashboard (`SQLite`):** Tracks total attempts, average/best score, score history chart, recent attempts, and most frequent weak topics in `studymate.db`.

## Project Structure
```text
├── app.py                  # Streamlit UI (Sidebar + Reader, Chat, Summary, Quiz, Progress)
├── src/
│   ├── config.py           # Loads API keys & model names from .env
│   ├── pdf_processor.py    # pypdf page-by-page extraction & 800-char chunking
│   ├── vector_store.py     # ChromaDB (./chroma_db) + all-MiniLM-L6-v2 embeddings
│   ├── llm.py              # Gemini / Groq generate() with rate-limit handling
│   ├── rag.py              # Grounded answer(question, doc_id) retrieval + prompting
│   ├── summary.py          # Batched whole-PDF summarization
│   ├── quiz.py             # Validated MCQ generator with retry
│   └── db.py               # SQLite studymate.db (attempts & weak_topics)
├── ui/
│   ├── styles.py           # Minimal warm-stone CSS & spring animations
│   └── components.py       # Reusable cards, chat bubbles, flashcards, charts
├── .streamlit/config.toml  # Light warm-neutral Streamlit theme
├── requirements.txt
└── .env.example
```

## Setup & Run Locally

1. **Create and activate a virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Configure `.env`:**
   ```powershell
   copy .env.example .env
   ```
   Open `.env` and add your `GEMINI_API_KEY` (or `GROQ_API_KEY` with `LLM_PROVIDER=groq`).

4. **Run the app:**
   ```powershell
   streamlit run app.py
   ```

5. **Run verification tests:**
   ```powershell
   python tests\test_pdf_processor.py
   python tests\test_vector_store.py
   python tests\test_rag.py
   python tests\test_full_flow.py
   ```
