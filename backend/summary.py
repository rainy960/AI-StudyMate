from backend.llm import format_context, generate

BATCH_CHAR_LIMIT = 18_000

SUMMARY_SYSTEM_PROMPT = (
    "You are AI StudyMate. Summarize the provided study PDF strictly from the text given. "
    "Use NO outside knowledge and cite page numbers like [Page X].\n"
    "Format your output in Markdown with these exact sections:\n"
    "## Overview\n"
    "A short 2-4 sentence overview of the document.\n\n"
    "## Key Points\n"
    "Group key points under clear topic subheadings (### Topic Name) as concise bullet points.\n\n"
    "## Important Terms\n"
    "Bullet list of key terms/concepts with brief definitions from the notes."
)

BATCH_SYSTEM_PROMPT = (
    "You are AI StudyMate. Extract a concise, faithful summary of this section of the PDF, "
    "preserving all topic headings, key points with [Page X] citations, and important terms."
)


def _split_into_batches(pages: list[dict], char_limit: int = BATCH_CHAR_LIMIT) -> list[str]:
    """Group all pages sequentially into character-bounded batches."""
    batches: list[str] = []
    current_blocks: list[str] = []
    current_len = 0

    for p in pages:
        text = (p.get("text") or "").strip()
        if not text:
            continue
        block = f"[Page {p['page']}]\n{text}"
        if current_blocks and current_len + len(block) > char_limit:
            batches.append("\n\n".join(current_blocks))
            current_blocks = [block]
            current_len = len(block)
        else:
            current_blocks.append(block)
            current_len += len(block)

    if current_blocks:
        batches.append("\n\n".join(current_blocks))
    return batches


def summarize_pages(
    pages: list[dict],
    filename: str = "document.pdf",
    batch_char_limit: int = BATCH_CHAR_LIMIT,
) -> str:
    """
    Summarize the entire uploaded PDF (all pages).
    For long PDFs exceeding batch_char_limit, summarizes in batches first and combines them.
    """
    batches = _split_into_batches(pages, char_limit=batch_char_limit)
    if not batches:
        return "No extractable text found to summarize."

    if len(batches) == 1:
        user_prompt = f"Document: {filename}\n\n{batches[0]}"
        return generate(SUMMARY_SYSTEM_PROMPT, user_prompt)

    batch_summaries: list[str] = []
    for idx, batch_text in enumerate(batches, start=1):
        part_prompt = (
            f"Document: {filename} (Batch {idx} of {len(batches)})\n\n{batch_text}"
        )
        batch_summaries.append(f"### Batch {idx}\n" + generate(BATCH_SYSTEM_PROMPT, part_prompt))

    combine_prompt = (
        f"Combine these {len(batch_summaries)} section summaries of '{filename}' into one unified "
        "summary following the exact format (## Overview, ## Key Points under headings, ## Important Terms):\n\n"
        + "\n\n".join(batch_summaries)
    )
    return generate(SUMMARY_SYSTEM_PROMPT, combine_prompt)


def generate_study_content(pages: list[dict], tool_name: str, filename: str = "document.pdf") -> str:
    """Generate Key Points & Formulas or Short-Answer Questions from the PDF."""
    instructions = {
        "Key Points & Formulas": (
            "Extract the key points, definitions, rules, and formulas from these notes as concise bullets. "
            "Cite page numbers like [Page X]."
        ),
        "Short-Answer Questions": (
            "Create 5 short-answer practice questions with concise model answers and explanations "
            "strictly from these notes. Cite [Page X]."
        ),
    }
    sys_prompt = instructions.get(tool_name, SUMMARY_SYSTEM_PROMPT)
    context = format_context(pages, filename=filename)
    return generate(sys_prompt, f"Document: {filename}\n\n{context}")


__all__ = ["summarize_pages", "generate_study_content"]
