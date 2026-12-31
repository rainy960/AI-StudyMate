# AI StudyMate — Planning Report & Architecture

**Author:** **Tamanna Arya**

## 1. Problem & Scope
- **Target Users:** Students, self-learners, and exam-prep candidates studying from dense lecture notes, textbooks, and revision PDFs.
- **Objective:** Transform static study PDFs into an interactive, source-backed learning companion that answers questions with exact file and page citations, explains tough concepts simply, generates flashcards/quizzes, and tracks weak topics over time.
- **Planned Features:**
  1. Multi-PDF text/Markdown extraction with page-range control and keyword search.
  2. Overlapping chunking and vector retrieval for grounded Q&A (`[filename — Page X]`).
  3. Topic summaries, key points/formulas, and simple concept explanations with examples.
  4. Flashcards, short-answer questions, and interactive MCQs with explanations.
  5. SQLite-backed quiz score history and weak-topic tracking.
  6. Strict grounded responses (explicitly states when information is unavailable).
- **Expected Outputs:** Page-indexed document reader, cited Q&A responses, revision flashcards/quizzes, `.txt`/`.md`/`.json` exports, and a persistent learning progress dashboard.

---

## 2. Tools & Technologies

| Layer | Selected Tool | Reason for Choice |
| :--- | :--- | :--- |
| **Language** | Python 3.13 | Rich ecosystem for PDF parsing, numerical retrieval, and rapid prototyping. |
| **Interface** | Streamlit | Fast reactive web UI with custom glassmorphic CSS, tabs, forms, and chat widgets. |
| **PDF Extraction** | PyMuPDF (`pymupdf`) & `pymupdf4llm` | High-speed, accurate page-level text and Markdown extraction. |
| **Chunking & Vector Retrieval** | FAISS (`faiss-cpu` `IndexFlatIP`) + TF-IDF / Dense Embeddings | Fast cosine-similarity vector retrieval using FAISS; supports dense Gemini embeddings (optional) and offline TF-IDF vectors (default). |
| **AI / Study Engine** | Built-in Local AI (Default) + Optional Gemini LLM (`google-genai`) | Works 100% offline with zero API keys by default; optionally upgrades to Gemini Cloud LLM + embeddings with automatic fallback. |
| **Progress Storage** | SQLite (`sqlite3`) | Zero-config relational database for persisting quiz attempts and per-topic mistake analytics. |

---

## 3. Approach & Architecture

### Step-by-Step Plan
1. **Ingestion:** User uploads one or more PDFs and selects extraction format (`Plain Text` or `Markdown`) and page range.
2. **Extraction & Cleaning:** `PyMuPDF` extracts page-indexed text; repeated headers/footers and near-duplicate lines are filtered.
3. **Chunking & Vectorization:** `chunk_pages` splits text into overlapping 450-character chunks tagged with `filename`, `page`, and `topic`; `LocalVectorStore` computes L2-normalized TF-IDF vectors.
4. **Retrieval & Grounded Generation:** User queries are vectorized and matched via cosine similarity (`min_score = 0.07`). Below-threshold queries return an explicit "Information Unavailable" response.
5. **Learning Features & Progress Storage:** Study tools generate summaries, explanations, flashcards, short-answer questions, and interactive MCQs; quiz submissions persist to SQLite (`quiz_attempts`, `topic_results`) for weak-area analysis.

### Labelled Architecture Diagram

```mermaid
flowchart LR
    UI["Interface<br/>(Streamlit Bubble UI)"] --> PDF["PDF Extraction<br/>(PyMuPDF / pymupdf4llm)"]
    PDF --> CHUNK["Chunking<br/>(450-char overlap + metadata)"]
    CHUNK --> EMB["Embeddings<br/>(TF-IDF Vectorizer)"]
    EMB --> VEC["Vector Storage<br/>(LocalVectorStore Index)"]
    UI -->|User Query| RET["Retrieval<br/>(Cosine Similarity Search)"]
    VEC --> RET
    RET --> AI["Local AI Engine<br/>(Grounded Q&A & Synthesis)"]
    AI --> LEARN["Learning Features<br/>(Summaries, Explanations, Flashcards, Quizzes)"]
    LEARN -->|Quiz Results & Mistakes| DB[("Progress Storage<br/>(SQLite DB)")]
    DB -->|Weak Topics & History| UI
```

---

## 4. Data & Testing Plan
- **Sample Study PDFs:** Multi-page lecture/revision PDFs (e.g., *Theory of Computation Revision Vault*, *CS Syllabus*) containing headings, formulas, definitions, and tables.
- **Verification Checklist:**
  - **Answer Accuracy & Grounding:** Query topics present in the PDF and verify exact passage retrieval; ask out-of-scope questions (e.g., unrelated topics) and confirm the app returns `"Information Unavailable"`.
  - **Page & File Citations:** Verify every Q&A answer, explanation, and quiz explanation displays `[filename — Page X]`.
  - **Quiz Quality & Progress Persistence:** Complete an interactive quiz with intentional mistakes, submit, and confirm SQLite records the score and flags the corresponding topic under **Weak Areas to Practice**.

---

## 5. Team & Timeline

| Milestone | Scope | Status / Target |
| :--- | :--- | :--- |
| **Milestone 1** | GitHub setup, PDF extraction, modular UI (`app.py`, `ui/`, `utils/`) | Completed |
| **Milestone 2** | Chunking, vector retrieval, grounded Q&A with `[filename — Page X]` | Completed |
| **Milestone 3** | Simple explanations, short-answer Q&A, interactive quiz & SQLite tracker | Completed |
| **Milestone 4** | End-to-end testing with sample PDFs, demo video & final review | Ready for Review |
- **Expected Challenges & Mitigations:**
  - *Repeated PDF headers/footers skewing summaries* → Mitigated via cross-page frequency filtering.
  - *Offline environments without API keys* → Mitigated via built-in NumPy TF-IDF Local AI engine.
