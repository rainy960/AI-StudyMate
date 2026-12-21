import random
import re
from collections import Counter
import numpy as np

from utils.vector_store import LocalVectorStore, chunk_pages, tokenize

SUMMARY_INTENT_WORDS = {"summary", "summarize", "summarise", "overview", "gist", "tldr"}
KEYPOINTS_INTENT_WORDS = {"formula", "formulas", "keypoints", "points", "tricks", "shortcuts", "rules"}
FLASHCARD_INTENT_WORDS = {"flashcard", "flashcards", "cards"}
QUIZ_INTENT_WORDS = {"quiz", "mcq", "mcqs", "test"}
SHORT_QA_INTENT_WORDS = {"short", "viva", "subjective"}


def _normalize_line(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _extract_clean_units(pages: list[dict], filename: str = "document.pdf") -> tuple[list[dict], list[dict]]:
    """
    Extract clean, deduplicated sentences and headings while removing
    repeated running headers/footers across pages.
    """
    raw_lines_by_page: list[tuple[int, list[str]]] = []
    line_page_freq: Counter[str] = Counter()

    for p in pages:
        page_num = p["page"]
        raw = p.get("text", "").strip()
        if not raw:
            continue
        lines = [re.sub(r"\s+", " ", ln).strip(" -•*\t") for ln in raw.splitlines()]
        lines = [ln for ln in lines if len(ln) >= 6]
        raw_lines_by_page.append((page_num, lines))
        for norm in {_normalize_line(ln) for ln in lines if ln}:
            if norm:
                line_page_freq[norm] += 1

    num_pages = max(1, len(raw_lines_by_page))
    repeated_threshold = 2 if num_pages >= 3 else 999

    units: list[dict] = []
    headings: list[dict] = []
    seen_units: list[set[str]] = []

    for page_num, lines in raw_lines_by_page:
        filtered = [
            ln for ln in lines
            if line_page_freq[_normalize_line(ln)] < repeated_threshold
            and not re.fullmatch(r"(page\s*)?\d+(\s*/\s*\d+)?", ln.lower())
        ]

        current_topic = f"Page {page_num}"
        for idx, ln in enumerate(filtered):
            if (
                10 <= len(ln) <= 95
                and not ln.endswith(".")
                and (re.match(r"^(\d+[\.\)]|[A-Z][A-Za-z0-9\s,&/\-()]+:)", ln) or ln.istitle())
            ):
                current_topic = ln.rstrip(":")
                next_ctx = filtered[idx + 1] if idx + 1 < len(filtered) else ""
                headings.append(
                    {"page": page_num, "filename": filename, "title": ln, "context": next_ctx}
                )

        merged_blocks: list[str] = []
        buf = ""
        for ln in filtered:
            if not buf:
                buf = ln
            elif buf.endswith((".", "!", "?", ";")) or len(buf) > 160:
                merged_blocks.append(buf)
                buf = ln
            else:
                buf = f"{buf} {ln}"
        if buf:
            merged_blocks.append(buf)

        for block in merged_blocks:
            for sent in re.split(r"(?<=[.!?])\s+", block):
                cleaned = re.sub(r"\s+", " ", sent).strip()
                toks = tokenize(cleaned)
                if len(cleaned) < 26 or len(toks) < 4:
                    continue
                tok_set = set(toks)
                if any(_jaccard(tok_set, prev) > 0.78 for prev in seen_units):
                    continue
                seen_units.append(tok_set)
                units.append(
                    {
                        "page": page_num,
                        "filename": filename,
                        "topic": current_topic,
                        "text": cleaned,
                        "tokens": toks,
                    }
                )

    return units, headings


def _rank_central_units(units: list[dict], top_k: int = 8) -> list[dict]:
    """Rank unique content units by centrality across the document."""
    if not units:
        return []
    store = LocalVectorStore(units)
    if store.matrix.size == 0:
        return units[:top_k]

    centroid = store.matrix.mean(axis=0)
    c_norm = np.linalg.norm(centroid)
    if c_norm > 0:
        centroid = centroid / c_norm

    scores = store.matrix @ centroid
    for i, u in enumerate(units):
        low = u["text"].lower()
        if any(marker in low for marker in (" is ", " means ", "=", "→", "⇒", ":")):
            scores[i] *= 1.15

    ranked = np.argsort(scores)[::-1]
    chosen_indices: list[int] = []
    page_counts: Counter[int] = Counter()

    for idx in ranked:
        page_num = units[int(idx)]["page"]
        if page_counts[page_num] >= 2 and len(units) > top_k:
            continue
        chosen_indices.append(int(idx))
        page_counts[page_num] += 1
        if len(chosen_indices) >= top_k:
            break

    chosen_indices.sort()
    return [units[i] for i in chosen_indices]


def local_explain_concept(
    pages: list[dict],
    concept: str,
    filename: str = "document.pdf",
    docs_map: dict[str, list[dict]] | None = None,
) -> str:
    """Explain a concept in simple language with supporting examples from the PDF(s)."""
    all_chunks: list[dict] = []
    if docs_map:
        for fname, doc_pages in docs_map.items():
            all_chunks.extend(chunk_pages(doc_pages, filename=fname))
    else:
        all_chunks = chunk_pages(pages, filename=filename)

    if not all_chunks:
        return "⚠️ No extractable text was found in the uploaded PDF(s)."

    store = LocalVectorStore(all_chunks)
    hits = store.search(concept, top_k=4, min_score=0.07)
    if not hits:
        return (
            f"⚠️ **Information Unavailable:** The uploaded document(s) do not contain enough "
            f"information about **\"{concept}\"**."
        )

    lines = [f"### 💡 Simple Explanation: {concept}\n"]
    primary = hits[0]
    lines.append(
        f"**Core Idea (in simple words):** {primary['text']} "
        f"**[{primary['filename']} — Page {primary['page']}]**\n"
    )

    example_hits = [
        h for h in hits
        if any(ex in h["text"].lower() for ex in ("example", "ex:", "e.g.", "suppose", "consider", "⇒"))
    ]
    if example_hits:
        ex = example_hits[0]
        lines.append(f"**Example from Document:** {ex['text']} **[{ex['filename']} — Page {ex['page']}]**\n")

    if len(hits) > 1:
        lines.append("**Related Points & Context:**")
        for h in hits[1:]:
            lines.append(f"- {h['text']} **[{h['filename']} — Page {h['page']}]**")

    return "\n".join(lines)


def local_answer_question(
    pages: list[dict],
    question: str,
    filename: str = "document.pdf",
    docs_map: dict[str, list[dict]] | None = None,
    top_k: int = 5,
) -> str:
    """
    Answer a question strictly grounded in uploaded PDF(s) using chunked vector retrieval,
    citing exact file name and page number.
    """
    raw_q_words = set(re.findall(r"[a-zA-Z]+", question.lower()))
    if raw_q_words & SUMMARY_INTENT_WORDS and len(raw_q_words) <= 8:
        return local_run_study_tool(pages, "Summarize PDF", filename=filename)
    if raw_q_words & KEYPOINTS_INTENT_WORDS and len(raw_q_words) <= 8:
        return local_run_study_tool(pages, "Key Points & Formulas", filename=filename)
    if raw_q_words & FLASHCARD_INTENT_WORDS and len(raw_q_words) <= 8:
        return local_run_study_tool(pages, "Flashcards", filename=filename)
    if raw_q_words & SHORT_QA_INTENT_WORDS and len(raw_q_words) <= 8:
        return local_run_study_tool(pages, "Short-Answer Questions", filename=filename)
    if raw_q_words & QUIZ_INTENT_WORDS and len(raw_q_words) <= 8:
        return local_run_study_tool(pages, "Quiz MCQs", filename=filename)

    if question.lower().strip().startswith(("explain ", "simplify ")):
        topic = re.sub(r"^(explain|simplify)\s+", "", question.strip(), flags=re.IGNORECASE)
        return local_explain_concept(pages, topic, filename=filename, docs_map=docs_map)

    all_chunks: list[dict] = []
    if docs_map:
        for fname, doc_pages in docs_map.items():
            all_chunks.extend(chunk_pages(doc_pages, filename=fname))
    else:
        all_chunks = chunk_pages(pages, filename=filename)

    if not all_chunks:
        return "⚠️ No extractable text was found in the uploaded PDF(s)."

    store = LocalVectorStore(all_chunks)
    hits = store.search(question, top_k=top_k, min_score=0.07)

    if not hits:
        return (
            "⚠️ **Information Unavailable:** The uploaded PDF(s) do not contain the answer to this question. "
            "Try asking about a topic present in your document."
        )

    best = hits[0]
    lines = [
        f"🤖 **Direct Answer:** {best['text']} **[{best['filename']} — Page {best['page']}]**\n",
    ]
    if len(hits) > 1:
        lines.append("**Supporting Passages:**")
        for item in hits[1:]:
            lines.append(f"- {item['text']} **[{item['filename']} — Page {item['page']}]**")
    return "\n".join(lines)


def generate_interactive_quiz(pages: list[dict], filename: str = "document.pdf", num_questions: int = 5) -> list[dict]:
    """Generate structured MCQ dictionaries for interactive quiz taking & SQLite score tracking."""
    units, _ = _extract_clean_units(pages, filename=filename)
    if not units:
        return []

    top = _rank_central_units(units, top_k=min(len(units), num_questions + 8))
    if len(top) > num_questions:
        random.shuffle(top)
    term_counts = Counter(
        t for u in units for t in u["tokens"] if len(t) >= 5 and not t.isdigit()
    )
    all_terms = [term for term, _ in term_counts.most_common(50)]
    quiz_items: list[dict] = []

    for idx, u in enumerate(top):
        candidates = [t for t in u["tokens"] if len(t) >= 5 and not t.isdigit()]
        if not candidates:
            continue
        target = max(candidates, key=lambda t: (term_counts[t] <= 12, len(t)))
        blanked = re.sub(rf"\b{re.escape(target)}\b", "______", u["text"], count=1, flags=re.IGNORECASE)
        if blanked == u["text"]:
            continue

        distractors = [t for t in all_terms if t != target]
        start_i = (len(quiz_items) * 3) % max(1, len(distractors) - 3)
        picked = distractors[start_i : start_i + 3]
        while len(picked) < 3:
            picked.append(f"concept_{len(picked) + 1}")

        pool = [target] + picked
        shift = (idx + 1) % 4
        options = pool[-shift:] + pool[:-shift]

        quiz_items.append(
            {
                "question": f"Fill in the blank: {blanked}",
                "options": options,
                "answer": target,
                "explanation": u["text"],
                "topic": u["topic"],
                "page": u["page"],
                "filename": filename,
            }
        )
        if len(quiz_items) >= num_questions:
            break

    return quiz_items


def generate_flashcards(
    pages: list[dict],
    filename: str = "document.pdf",
    limit: int = 8,
) -> list[dict]:
    """Generate structured flashcard dicts with front (question), back (answer), and citation."""
    units, _ = _extract_clean_units(pages, filename=filename)
    if not units:
        return []

    colon_cards = [
        u for u in units
        if ":" in u["text"] and 4 <= len(u["text"].split(":", 1)[0].strip()) <= 65
    ]
    source_pool = colon_cards[:6] + [
        u for u in _rank_central_units(units, top_k=10) if u not in colon_cards[:6]
    ]

    cards: list[dict] = []
    for idx, u in enumerate(source_pool[:limit], start=1):
        text = u["text"]
        if ":" in text:
            head, tail = text.split(":", 1)
            if 4 <= len(head.strip()) <= 65 and len(tail.strip()) >= 12:
                cards.append(
                    {
                        "index": idx,
                        "front": f"What does {head.strip()} state or mean?",
                        "back": tail.strip(),
                        "filename": filename,
                        "page": u["page"],
                    }
                )
                continue
        topic_words = [w.title() for w in u["tokens"][:3]]
        topic = " ".join(topic_words) if topic_words else f"Concept {idx}"
        cards.append(
            {
                "index": idx,
                "front": f"Explain {topic} based on the notes.",
                "back": text,
                "filename": filename,
                "page": u["page"],
            }
        )
    return cards


def local_run_study_tool(pages: list[dict], tool_name: str, filename: str = "document.pdf") -> str:
    """Run Summarize, Key Points, Flashcards, Short-Answer Q&A, or Quiz MCQs offline."""
    units, headings = _extract_clean_units(pages, filename=filename)
    if not units:
        return "⚠️ No extractable text was found in this PDF."

    if tool_name == "Summarize PDF":
        top = _rank_central_units(units, top_k=min(10, max(5, len(pages) + 2)))
        lines = ["### 📋 Document Overview"]
        if headings:
            unique_topics: list[str] = []
            seen_h: set[str] = set()
            for h in headings:
                norm = _normalize_line(h["title"])
                if norm not in seen_h:
                    seen_h.add(norm)
                    unique_topics.append(f"{h['title']} *({filename} — Page {h['page']})*")
                if len(unique_topics) >= 6:
                    break
            lines.append("**Main Topics Covered:** " + " • ".join(unique_topics) + "\n")

        lines.append("### ✨ Key Takeaways")
        for u in top:
            lines.append(f"- {u['text']} **[{filename} — Page {u['page']}]**")
        return "\n".join(lines)

    if tool_name == "Key Points & Formulas":
        formula_hits = [
            u for u in units
            if any(sym in u["text"] for sym in ("=", "→", "⇒", "O(", "≤", "≥", "∈", "∪", "∩"))
            or any(
                kw in u["text"].lower()
                for kw in ("formula", "theorem", "rule", "trick", "complexity", "lemma", "bound", "always")
            )
        ]
        chosen = formula_hits[:12] if len(formula_hits) >= 4 else _rank_central_units(units, top_k=10)
        lines = ["### 🎯 Key Points, Rules & Formulas\n"]
        for u in chosen:
            lines.append(f"- {u['text']} **[{filename} — Page {u['page']}]**")
        return "\n".join(lines)

    if tool_name == "Flashcards":
        colon_cards = [
            u for u in units
            if ":" in u["text"] and 4 <= len(u["text"].split(":", 1)[0].strip()) <= 65
        ]
        source_pool = colon_cards[:6] + [
            u for u in _rank_central_units(units, top_k=10) if u not in colon_cards[:6]
        ]

        lines = ["### 🗂 Study Flashcards\n"]
        for idx, u in enumerate(source_pool[:8], start=1):
            text = u["text"]
            if ":" in text:
                head, tail = text.split(":", 1)
                if 4 <= len(head.strip()) <= 65 and len(tail.strip()) >= 12:
                    lines.append(
                        f"**Card {idx} — Q:** What does **{head.strip()}** state or mean?\n"
                        f"**A:** {tail.strip()} **[{filename} — Page {u['page']}]**\n"
                    )
                    continue
            topic_words = [w.title() for w in u["tokens"][:3]]
            topic = " ".join(topic_words) if topic_words else f"Concept {idx}"
            lines.append(
                f"**Card {idx} — Q:** Explain **{topic}** based on the notes.\n"
                f"**A:** {text} **[{filename} — Page {u['page']}]**\n"
            )
        return "\n".join(lines)

    if tool_name == "Short-Answer Questions":
        top = _rank_central_units(units, top_k=6)
        lines = ["### ✍️ Short-Answer Practice Questions\n"]
        for idx, u in enumerate(top[:5], start=1):
            topic_words = [w.title() for w in u["tokens"][:3]]
            topic = " ".join(topic_words) if topic_words else f"Topic {idx}"
            lines.append(
                f"**Q{idx}.** Briefly explain **{topic}** as described in the notes.\n"
                f"- **Answer:** {u['text']} **[{filename} — Page {u['page']}]**\n"
            )
        return "\n".join(lines)

    if tool_name == "Quiz MCQs":
        quiz_items = generate_interactive_quiz(pages, filename=filename, num_questions=5)
        if not quiz_items:
            return "⚠️ Not enough distinct text to generate quiz questions from this PDF."

        lines = ["### ❓ Practice Quiz (MCQs)\n"]
        answers: list[str] = []
        letters = ["A", "B", "C", "D"]
        for q_num, item in enumerate(quiz_items, start=1):
            lines.append(f"**Q{q_num}.** {item['question']} **[{filename} — Page {item['page']}]**")
            for opt_letter, opt_val in zip(letters, item["options"]):
                lines.append(f"- **{opt_letter})** {opt_val}")
            lines.append("")
            correct_letter = letters[item["options"].index(item["answer"])]
            answers.append(
                f"- **Q{q_num}:** **{correct_letter}) {item['answer']}** — *{item['explanation']}* **[{filename} — Page {item['page']}]**"
            )
        lines.append("---\n### ✅ Answer Key")
        lines.extend(answers)
        return "\n".join(lines)

    raise ValueError(f"Unknown study tool: {tool_name}")
