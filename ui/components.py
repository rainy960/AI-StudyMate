import html
import re
import streamlit as st


def format_file_size(num_bytes: int) -> str:
    """Format byte size into a compact human-readable string."""
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def highlight_text(raw_text: str, query: str) -> str:
    """Escape HTML in extracted text and highlight keyword matches safely."""
    escaped = html.escape(raw_text)
    if not query:
        return escaped
    pattern = re.compile(re.escape(html.escape(query)), re.IGNORECASE)
    return pattern.sub(lambda m: f'<mark class="search-hit">{m.group(0)}</mark>', escaped)


def render_hero() -> None:
    """Render the top hero bubble card."""
    st.markdown(
        """
        <section class="hero-bubble">
            <div class="hero-pill">
                <span class="hero-dot" aria-hidden="true"></span>
                <span>Intelligent Document Workspace</span>
            </div>
            <div class="hero-title">AI StudyMate | AI PDF Reader</div>
            <div class="hero-subtitle">
                Drop in any PDF to extract clean, page-indexed text inside a calm, distraction-free workspace.
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_status_bubble(message: str, pills: list[str]) -> None:
    """Render a frosted status pill bar with metadata chips."""
    safe_msg = html.escape(message)
    pills_html = "".join(f'<span class="meta-pill">{html.escape(p)}</span>' for p in pills)
    st.markdown(
        f"""
        <div class="status-bubble" role="status">
            <span>{safe_msg}</span>
            <div class="meta-pills">{pills_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_page_jump_pills(pages: list[dict]) -> None:
    """Render clickable anchor pills for jumping to any extracted page."""
    if len(pages) <= 1:
        return
    links = "".join(
        f'<a class="page-jump-pill" href="#pdf-page-{p["page"]}">P{p["page"]}</a>'
        for p in pages
    )
    st.markdown(
        f"""
        <nav class="page-jump-bar" aria-label="Jump to page">
            <span class="page-jump-label">Jump to:</span>
            {links}
        </nav>
        """,
        unsafe_allow_html=True,
    )


def render_page_bubble(page_data: dict, search_query: str = "") -> None:
    """Render a single page inside a unified glassmorphic bubble card."""
    page_number = page_data["page"]
    raw_text = page_data["text"]
    trimmed = raw_text.strip()
    word_count = len(trimmed.split()) if trimmed else 0
    mode_label = "Markdown" if page_data.get("mode") == "markdown" else "Text"

    body_html = (
        highlight_text(trimmed, search_query)
        if trimmed
        else '<span class="page-empty">No extractable text found on this page.</span>'
    )

    st.markdown(
        f"""
        <article class="page-bubble" id="pdf-page-{page_number}">
            <header class="page-bubble-top">
                <span class="page-badge">Page {page_number}</span>
                <div class="page-stats">
                    <span class="page-stat-chip">{mode_label}</span>
                    <span class="page-stat-chip">{word_count:,} words</span>
                    <span class="page-stat-chip">{len(raw_text):,} chars</span>
                </div>
            </header>
            <div class="page-bubble-body">{body_html}</div>
        </article>
        """,
        unsafe_allow_html=True,
    )


def render_ai_result_bubble(title: str, content: str) -> None:
    """Render an AI study tool output inside a styled glassmorphic bubble."""
    safe_title = html.escape(title)
    st.markdown(
        f"""
        <div class="ai-bubble">
            <div class="page-bubble-top">
                <span class="page-badge">✨ {safe_title}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(content)


def render_weak_topic_card(topic: str, accuracy: float, mistakes: int, attempts: int) -> None:
    """Render a weak topic inside a sleek glassmorphic tracker card."""
    st.markdown(
        f"""
        <div class="tracker-card">
            <div>
                <div class="tracker-title">{html.escape(topic)}</div>
                <div class="tracker-sub">{mistakes} mistake(s) across {attempts} question(s)</div>
            </div>
            <span class="tracker-pill-warn">Accuracy: {accuracy}%</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_quiz_attempt_card(filename: str, score: int, total: int, percentage: float, created_at: str) -> None:
    """Render a recent quiz attempt inside a sleek glassmorphic history card."""
    st.markdown(
        f"""
        <div class="tracker-card">
            <div>
                <div class="tracker-title">📄 {html.escape(filename)}</div>
                <div class="tracker-sub">🕒 {html.escape(str(created_at))}</div>
            </div>
            <span class="tracker-pill-score">{score}/{total} • {percentage}%</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_quiz_question_card(index: int, question: str, topic: str, filename: str, page: int) -> None:
    """Render a sleek question card inside the interactive quiz."""
    st.markdown(
        f"""
        <div class="quiz-q-card">
            <span class="quiz-q-meta">Q{index} • {html.escape(topic)} • {html.escape(filename)} — Page {page}</span>
            <div class="quiz-q-text">{html.escape(question)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_quiz_result_card(index: int, result: dict) -> None:
    """Render a graded quiz question result inside a clean glass card."""
    icon = "✅" if result["is_correct"] else "❌"
    pill_cls = "tracker-pill-score" if result["is_correct"] else "tracker-pill-warn"
    chosen = html.escape(result["chosen"] or "Not answered")
    answer = html.escape(result["answer"])
    explanation = html.escape(result["explanation"])
    topic = html.escape(result["topic"])
    fname = html.escape(result["filename"])
    page = result["page"]
    st.markdown(
        f"""
        <div class="tracker-card">
            <div>
                <div class="tracker-title">{icon} Q{index} ({topic})</div>
                <div class="tracker-sub">Your answer: <strong>{chosen}</strong> &nbsp;|&nbsp; Correct: <strong>{answer}</strong></div>
                <div class="tracker-sub">{explanation} <strong>[{fname} — Page {page}]</strong></div>
            </div>
            <span class="{pill_cls}">{"Correct" if result["is_correct"] else "Review"}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_flashcards(cards: list[dict]) -> None:
    """Render study flashcards as interactive click-to-reveal glass cards."""
    if not cards:
        st.info("Not enough extractable text to generate flashcards from this PDF.")
        return

    total = len(cards)
    card_html_parts: list[str] = ['<div class="flashcard-grid">']
    for c in cards:
        front = html.escape(c["front"])
        back = html.escape(c["back"])
        fname = html.escape(c["filename"])
        page = c["page"]
        idx = c["index"]
        card_html_parts.append(
            f'<div class="flashcard">'
            f'<div>'
            f'<div class="flashcard-top">'
            f'<span class="flashcard-num">Card {idx} / {total}</span>'
            f'<span class="flashcard-cite">{fname} • P{page}</span>'
            f'</div>'
            f'<div class="flashcard-front">{front}</div>'
            f'</div>'
            f'<details class="flashcard-flip">'
            f'<summary>🔄 Reveal Answer</summary>'
            f'<div class="flashcard-back">{back}</div>'
            f'</details>'
            f'</div>'
        )
    card_html_parts.append("</div>")
    st.markdown("".join(card_html_parts), unsafe_allow_html=True)
