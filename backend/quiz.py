import json
import re

from backend.llm import format_context, generate, parse_json_list

MAX_CONTEXT_CHARS = 36_000

QUIZ_SYSTEM_PROMPT = (
    "You are AI StudyMate. Generate multiple-choice questions strictly from the provided PDF pages. "
    "Use NO outside knowledge.\n"
    "Return ONLY a valid JSON array (no markdown fences, no extra text). "
    "Each object MUST have these exact keys:\n"
    '- "question": string\n'
    '- "options": array of exactly 4 distinct option strings\n'
    '- "correct_index": integer (0, 1, 2, or 3)\n'
    '- "topic": short 2-4 word topic label\n'
    '- "page": integer page number where the answer appears\n'
    '- "explanation": 1-sentence explanation grounded in the PDF'
)


def _validate_quiz_json(raw: str, filename: str, num_questions: int) -> list[dict]:
    """Parse and strictly validate LLM quiz JSON output."""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE)
    match = re.search(r"\[.*\]", cleaned, flags=re.DOTALL)
    if match:
        cleaned = match.group(0)

    data = json.loads(cleaned)
    if not isinstance(data, list) or not data:
        raise ValueError("Quiz JSON must be a non-empty list.")

    validated: list[dict] = []
    for item in data[:num_questions]:
        if not isinstance(item, dict):
            raise ValueError("Each quiz item must be a JSON object.")

        question = str(item.get("question", "")).strip()
        options = item.get("options")
        correct_index = item.get("correct_index")
        topic = str(item.get("topic", "General")).strip() or "General"
        explanation = str(item.get("explanation", "")).strip()

        if not question or not explanation:
            raise ValueError("Quiz item missing question or explanation.")
        if not isinstance(options, list) or len(options) != 4:
            raise ValueError("Quiz item must have exactly 4 options.")
        if not isinstance(correct_index, int) or isinstance(correct_index, bool) or not (0 <= correct_index <= 3):
            raise ValueError("Quiz item correct_index must be an integer between 0 and 3.")

        try:
            page_num = max(1, int(item.get("page", 1)))
        except (TypeError, ValueError) as exc:
            raise ValueError("Quiz item page must be an integer.") from exc

        opt_strs = [str(o).strip() for o in options]
        validated.append(
            {
                "question": question,
                "options": opt_strs,
                "correct_index": correct_index,
                "answer": opt_strs[correct_index],
                "topic": topic,
                "page": page_num,
                "explanation": explanation,
                "filename": filename,
            }
        )

    if not validated:
        raise ValueError("No valid quiz questions found.")
    return validated


def generate_mcq_quiz(
    pages: list[dict],
    filename: str = "document.pdf",
    num_questions: int = 5,
) -> list[dict]:
    """
    Generate MCQs (default 5) strictly from the uploaded PDF.
    Validates JSON schema and retries once if invalid.
    """
    doc_context = "\n\n".join(
        f"[Page {p['page']}]\n{(p.get('text') or '').strip()}"
        for p in pages
        if (p.get("text") or "").strip()
    )[:MAX_CONTEXT_CHARS]

    if not doc_context:
        raise ValueError("No extractable text available to generate a quiz.")

    user_prompt = (
        f"Generate exactly {num_questions} multiple-choice questions strictly from the PDF text below.\n\n"
        f"Document: {filename}\n\n{doc_context}"
    )

    last_err: Exception | None = None
    for attempt in range(2):
        prompt = user_prompt
        if attempt == 1:
            prompt += (
                "\n\nIMPORTANT: Your previous response was invalid JSON. "
                "Return ONLY a valid JSON array with keys: question, options (4 items), "
                "correct_index (0-3), topic, page, explanation."
            )
        raw = generate(QUIZ_SYSTEM_PROMPT, prompt)
        try:
            return _validate_quiz_json(raw, filename=filename, num_questions=num_questions)
        except Exception as exc:
            last_err = exc

    raise ValueError(f"Failed to generate valid quiz JSON after retry: {last_err}")


def generate_flashcards(
    pages: list[dict],
    filename: str = "document.pdf",
    limit: int = 8,
) -> list[dict]:
    """Generate structured flashcard objects strictly from the uploaded PDF."""
    context = format_context(pages, filename=filename, max_chars=MAX_CONTEXT_CHARS)
    sys_prompt = (
        f"Generate {limit} concise study flashcards strictly from the document. "
        "Return ONLY a valid JSON array of objects with keys: "
        '"front" (question), "back" (concise answer), "page" (integer page number).'
    )
    raw = generate(sys_prompt, f"Document: {filename}\n\n{context}")
    items = parse_json_list(raw)
    cards: list[dict] = []
    for idx, item in enumerate(items[:limit], start=1):
        front = str(item.get("front", "")).strip()
        back = str(item.get("back", "")).strip()
        if front and back:
            cards.append(
                {
                    "index": idx,
                    "front": front,
                    "back": back,
                    "filename": filename,
                    "page": max(1, int(item.get("page", 1))),
                }
            )
    return cards


__all__ = ["generate_mcq_quiz", "generate_flashcards"]
