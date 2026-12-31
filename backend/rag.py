from backend.llm import generate
from backend.vector_store import search

NOT_FOUND_MESSAGE = "Sorry, this is not in the uploaded notes."
MAX_COSINE_DISTANCE = 1.15

RAG_SYSTEM_PROMPT = (
    "You are AI StudyMate, a strict document-grounded study assistant.\n"
    "Rules:\n"
    "1. Answer ONLY using the provided context chunks from the uploaded notes. Use NO outside knowledge.\n"
    "2. If the answer is not explicitly supported by the provided context, reply with EXACTLY:\n"
    f"{NOT_FOUND_MESSAGE}\n"
    "   Do NOT include any page number or extra words when the answer is not in the notes.\n"
    "3. Otherwise, give a clear, accurate answer and include ONLY the source page number(s) "
    "actually used (e.g., (Source: Page 2) or (Source: Pages 1, 3))."
)


GENERAL_SYSTEM_PROMPT = (
    "You are AI StudyMate. The user's question was not found in their uploaded PDF notes. "
    "Provide a clear, accurate, concise answer using your general knowledge."
)


def answer(
    question: str,
    doc_id: str | list[str],
    allow_general_fallback: bool = False,
) -> str:
    """
    Retrieve top 4 chunks for doc_id (or list of doc_ids) and generate a strictly
    context-grounded answer with source page number(s).
    If allow_general_fallback=True and the PDF does not contain the answer,
    falls back to the LLM API for a clearly labelled general answer.
    """
    doc_ids = [doc_id] if isinstance(doc_id, str) else list(doc_id)
    if not question.strip():
        return NOT_FOUND_MESSAGE

    all_hits: list[dict] = []
    for did in doc_ids:
        all_hits.extend(search(question, did, k=4))

    all_hits.sort(key=lambda h: h["distance"])
    top_chunks = [h for h in all_hits[:4] if h["distance"] <= MAX_COSINE_DISTANCE]

    if not top_chunks:
        if allow_general_fallback:
            general_reply = generate(GENERAL_SYSTEM_PROMPT, question).strip()
            return f"**Not in uploaded PDF — General AI Answer:**\n\n{general_reply}"
        return NOT_FOUND_MESSAGE

    context_blocks = [
        f"[Page {chunk['page']}]\n{chunk['text']}"
        for chunk in top_chunks
    ]
    user_prompt = (
        "Context chunks:\n"
        + "\n\n".join(context_blocks)
        + f"\n\nQuestion: {question}"
    )

    reply = generate(RAG_SYSTEM_PROMPT, user_prompt).strip()
    if not reply or NOT_FOUND_MESSAGE.lower() in reply.lower():
        if allow_general_fallback:
            general_reply = generate(GENERAL_SYSTEM_PROMPT, question).strip()
            return f"**Not in uploaded PDF — General AI Answer:**\n\n{general_reply}"
        return NOT_FOUND_MESSAGE
    return reply


def ask_with_rag(
    question: str,
    doc_ids: list[str],
    top_k: int = 4,
    provider: str | None = None,
) -> tuple[str, list[dict]]:
    """Compatibility helper returning (answer_text, retrieved_hits)."""
    all_hits: list[dict] = []
    for did in doc_ids:
        all_hits.extend(search(question, did, k=top_k))
    all_hits.sort(key=lambda h: h["distance"])
    hits = [h for h in all_hits[:top_k] if h["distance"] <= MAX_COSINE_DISTANCE]
    return answer(question, doc_ids), hits


def explain_with_rag(
    concept: str,
    doc_ids: list[str],
    top_k: int = 4,
) -> str:
    """Retrieve relevant chunks from ChromaDB and explain a concept simply."""
    all_hits: list[dict] = []
    for did in doc_ids:
        all_hits.extend(search(concept, did, k=top_k))
    all_hits.sort(key=lambda h: h["distance"])
    hits = [h for h in all_hits[:top_k] if h["distance"] <= MAX_COSINE_DISTANCE]
    if not hits:
        return NOT_FOUND_MESSAGE

    context = "\n\n".join(f"[Page {h['page']}]\n{h['text']}" for h in hits)
    system_prompt = (
        "Explain the requested concept in simple, student-friendly words with an example, "
        "using ONLY the provided context. Cite source page numbers like (Source: Page X). "
        f"If the context does not cover the concept, reply with EXACTLY: {NOT_FOUND_MESSAGE}"
    )
    reply = generate(system_prompt, f"Concept: {concept}\n\nContext:\n{context}").strip()
    if not reply or NOT_FOUND_MESSAGE.lower() in reply.lower():
        return NOT_FOUND_MESSAGE
    return reply
