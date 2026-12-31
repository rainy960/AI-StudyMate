from functools import lru_cache
import html
import re
import streamlit as st
from ui.assets import asset_data_uri, asset_img_html
from ui.cat import cat_img_html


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


@lru_cache(maxsize=1)
def _sidebar_wordmark_html() -> str:
    cat_html = cat_img_html("sidebar_head", size=84, alt="AI StudyMate cat", extra_class="sm-wordmark-cat")
    return (
        f'<div class="sm-wordmark">'
        f'{cat_html}'
        f'<div class="sm-wordmark-text"><span class="sm-wordmark-ai">AI</span> StudyMate</div>'
        f'</div>'
    )


def render_sidebar_wordmark() -> None:
    """Render the graduate-cap cat head and AI StudyMate title at the top of the sidebar."""
    st.markdown(_sidebar_wordmark_html(), unsafe_allow_html=True)


def format_page_count(page_count: int) -> str:
    """Format page count with singular/plural grammar."""
    return f"{page_count} page" if page_count == 1 else f"{page_count} pages"


def render_sidebar_file_card(filename: str, size_label: str, page_count: int) -> None:
    """Render compact lavender active file card in sidebar."""
    st.markdown(
        f'<div class="sm-file-card">'
        f'<div class="sm-file-top">'
        f'<span class="sm-file-dot"></span>'
        f'<div class="sm-file-name">{html.escape(filename)}</div>'
        f'</div>'
        f'<div class="sm-file-meta">{html.escape(size_label)} · {format_page_count(page_count)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


@lru_cache(maxsize=2)
def _sidebar_bottom_html(has_active_doc: bool) -> str:
    wave_html = (
        f'<div class="sm-sidebar-wave">'
        f'<img src="{asset_data_uri("wave_sidebar.svg")}" alt="" style="width:100%;height:44px;display:block;"/>'
        f'</div>'
    )
    if has_active_doc:
        target_icon = asset_img_html("icon_target.svg", width=28, height=28, alt="Target")
        return (
            f'<div class="sm-sidebar-bottom">'
            f'<div class="sm-study-smart-card">'
            f'{target_icon}'
            f'<div class="sm-study-smart-title">Study Smart<br/>Achieve More!</div>'
            f'</div>'
            f'{wave_html}'
            f'</div>'
        )
    cat_books = cat_img_html("sitting_books", size=105, alt="Cat sitting on books")
    return (
        f'<div class="sm-sidebar-bottom">'
        f'{cat_books}'
        f'<div class="sm-sidebar-tagline">Learn • Analyze • Grow</div>'
        f'{wave_html}'
        f'</div>'
    )


def render_sidebar_bottom(has_active_doc: bool) -> None:
    """Render the sidebar bottom section (cat on books on welcome; Study Smart card when active) + waves."""
    st.markdown(_sidebar_bottom_html(has_active_doc), unsafe_allow_html=True)


def render_slim_header(filename: str, status_label: str = "Ready", is_ready: bool = False) -> None:
    """Render the white pill header with small cat avatar, orange '/', and status pill."""
    cat_html = cat_img_html("header_avatar", size=34, alt="Cat avatar")
    pill_cls = "ready" if is_ready else "waiting"
    st.markdown(
        f'<header class="sm-header">'
        f'<div class="sm-header-left">'
        f'{cat_html}'
        f'<div class="sm-breadcrumb">'
        f'<span class="sm-breadcrumb-label">Active document</span>'
        f'<span class="sm-breadcrumb-sep">/</span>'
        f'<span class="sm-breadcrumb-file">{html.escape(filename)}</span>'
        f'</div>'
        f'</div>'
        f'<span class="sm-status-pill {pill_cls}"><span class="sm-status-dot"></span>{html.escape(status_label)}</span>'
        f'</header>',
        unsafe_allow_html=True,
    )


@lru_cache(maxsize=1)
def _welcome_card_html() -> str:
    burst_html = asset_img_html("burst.svg", width=36, height=36, alt="", css_class="sm-welcome-burst")
    cat_html = cat_img_html("reading_books", size=205, alt="Cat reading on books", extra_class="sm-welcome-cat")
    sparkle_html = asset_img_html("sparkle.svg", width=20, height=20, alt="")
    heart_html = asset_img_html("heart.svg", width=18, height=18, alt="")
    wave_uri = asset_data_uri("wave_welcome.svg")
    icons_row = "".join([
        asset_img_html("icon_doc.svg", width=34, height=34, alt="Document"),
        asset_img_html("icon_bulb.svg", width=34, height=34, alt="Ideas"),
        asset_img_html("icon_cap.svg", width=34, height=34, alt="Learn"),
        asset_img_html("icon_chart.svg", width=34, height=34, alt="Progress"),
    ])
    return (
        f'<div class="sm-welcome-card">'
        f'<div class="sm-welcome-hero">{burst_html}{cat_html}</div>'
        f'<div><div class="sm-welcome-title">Welcome to AI StudyMate {sparkle_html}{heart_html}</div></div>'
        f'<div class="sm-welcome-desc">'
        f'Upload a study PDF from the sidebar and click <strong>Extract Text</strong><br/>'
        f'to start reading, asking source-backed questions,<br/>'
        f'generating summaries &amp; flashcards, and tracking your quiz<br/>'
        f'progress.'
        f'</div>'
        f'<div class="sm-welcome-waves-wrap">'
        f'<img src="{wave_uri}" alt="" class="sm-welcome-waves-bg"/>'
        f'<div class="sm-welcome-icons">{icons_row}</div>'
        f'</div>'
        f'</div>'
    )


def render_welcome_card() -> None:
    """Render the tall cream-to-lavender welcome card matching design/reference.png."""
    st.markdown(_welcome_card_html(), unsafe_allow_html=True)


@lru_cache(maxsize=16)
def _tab_banner_html(pose: str, title: str, subtitle: str, faded_icon: str) -> str:
    cat_html = cat_img_html(pose, size=108, alt=f"StudyMate cat {pose}")
    sparkle_html = asset_img_html("sparkle.svg", width=20, height=20, alt="")
    wave_uri = asset_data_uri("wave_banner.svg")
    faded_html = asset_img_html(faded_icon, width=42, height=42, alt="", css_class="sm-tab-banner-faded-icon")
    return (
        f'<div class="sm-tab-banner">'
        f'<img src="{wave_uri}" alt="" class="sm-tab-banner-wave"/>'
        f'{faded_html}'
        f'{cat_html}'
        f'<div class="sm-tab-banner-content">'
        f'<div class="sm-tab-banner-title">{html.escape(title)} {sparkle_html}</div>'
        f'<div class="sm-tab-banner-sub">{html.escape(subtitle)}</div>'
        f'</div>'
        f'</div>'
    )


def render_tab_banner(pose: str, title: str, subtitle: str, faded_icon: str = "icon_chart.svg") -> None:
    """Render the ~140px pastel banner with matching cat, sparkle, faded icon, and waves."""
    st.markdown(_tab_banner_html(pose, title, subtitle, faded_icon), unsafe_allow_html=True)


def render_page_jump_pills(pages: list[dict]) -> None:
    """Render clickable anchor pills (All pages + Page N)."""
    if len(pages) <= 1:
        return
    all_chip = '<a class="page-jump-pill active" href="#top">All pages</a>'
    links = "".join(
        f'<a class="page-jump-pill" href="#pdf-page-{p["page"]}">Page {p["page"]}</a>'
        for p in pages
    )
    st.markdown(
        f'<nav class="page-jump-bar" aria-label="Jump to page">{all_chip}{links}</nav>',
        unsafe_allow_html=True,
    )


def _page_bubble_html(page_data: dict, search_query: str = "", index: int = 0) -> str:
    page_number = page_data["page"]
    raw_text = page_data["text"]
    trimmed = raw_text.strip()
    first_line = next((ln.strip() for ln in trimmed.splitlines() if ln.strip()), f"Page {page_number}")
    title_preview = first_line[:68] + ("…" if len(first_line) > 68 else "")
    body_html = (
        highlight_text(trimmed, search_query)
        if trimmed
        else '<span style="color:#6B6790;font-style:italic;">No extractable text found on this page.</span>'
    )
    return (
        f'<article class="sm-card" id="pdf-page-{page_number}">'
        f'<div class="page-card-head">'
        f'<span class="page-card-title">{html.escape(title_preview)}</span>'
        f'<span class="page-card-meta">p. {page_number}</span>'
        f'</div>'
        f'<div class="page-card-body">{body_html}</div>'
        f'</article>'
    )


def render_page_bubble(page_data: dict, search_query: str = "", index: int = 0) -> None:
    st.markdown(_page_bubble_html(page_data, search_query, index=index), unsafe_allow_html=True)


def render_page_bubbles_batch(pages: list[dict], search_query: str = "") -> None:
    if not pages:
        return
    st.markdown(
        "".join(_page_bubble_html(p, search_query, index=idx) for idx, p in enumerate(pages)),
        unsafe_allow_html=True,
    )


def render_chat_bubble(role: str, content: str) -> None:
    safe = html.escape(content).replace("\n", "<br/>")
    if role == "user":
        st.markdown(
            f'<div class="chat-row-user"><div class="chat-bubble-user">{safe}</div></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="chat-row-assistant"><div class="chat-bubble-assistant">{safe}</div></div>',
            unsafe_allow_html=True,
        )


def render_flashcards(cards: list[dict]) -> None:
    if not cards:
        st.markdown('<div class="chat-empty-state">No flashcards generated yet.</div>', unsafe_allow_html=True)
        return
    items_html = []
    for idx, card in enumerate(cards, start=1):
        front = html.escape(str(card.get("front") or card.get("question") or ""))
        back = html.escape(str(card.get("back") or card.get("answer") or ""))
        topic = html.escape(str(card.get("topic") or f"Card {idx}"))
        items_html.append(
            f'<div class="flashcard">'
            f'<div>'
            f'<div class="flashcard-top"><span class="flashcard-label">Card {idx}</span><span class="flashcard-tag">{topic}</span></div>'
            f'<div class="flashcard-front">{front}</div>'
            f'</div>'
            f'<details class="flashcard-flip"><summary>Reveal answer</summary><div class="flashcard-back">{back}</div></details>'
            f'</div>'
        )
    st.markdown(f'<div class="flashcard-grid">{"".join(items_html)}</div>', unsafe_allow_html=True)


def render_quiz_question_card(q_index: int, total: int, question: str, topic: str = "") -> None:
    meta = f"Question {q_index} of {total}" + (f" · {html.escape(topic)}" if topic else "")
    st.markdown(
        f'<div class="quiz-q-card">'
        f'<div class="quiz-q-meta">{meta}</div>'
        f'<div class="quiz-q-text">{html.escape(question)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_quiz_result_card(is_correct: bool, question: str, user_answer: str, correct_answer: str, explanation: str = "") -> None:
    css_class = "quiz-result-correct" if is_correct else "quiz-result-wrong"
    badge = "Correct" if is_correct else "Needs review"
    exp_html = f'<div style="margin-top:0.3rem;opacity:0.92;">{html.escape(explanation)}</div>' if explanation else ""
    st.markdown(
        f'<div class="{css_class}">'
        f'<strong>{badge}</strong> — {html.escape(question)}<br/>'
        f'<span>Your answer: {html.escape(user_answer)}</span>'
        + (f' · <span>Correct: {html.escape(correct_answer)}</span>' if not is_correct else "")
        + exp_html
        + '</div>',
        unsafe_allow_html=True,
    )


def render_metric_card(
    label: str,
    value: str,
    sub: str = "",
    icon_file: str = "icon_check.svg",
    sub_icon_file: str = "",
) -> None:
    """Render a KPI card matching design/reference.png."""
    icon_html = asset_img_html(icon_file, width=22, height=22, alt="")
    sub_icon_html = asset_img_html(sub_icon_file, width=14, height=14, alt="") if sub_icon_file else ""
    sub_html = f'<div class="metric-sub">{sub_icon_html}<span>{html.escape(sub)}</span></div>' if sub else ""
    st.markdown(
        f'<div class="sm-kpi-card">'
        f'<div class="sm-kpi-top">{icon_html}<div class="metric-label">{html.escape(label)}</div></div>'
        f'<div class="metric-value">{html.escape(value)}</div>'
        f'{sub_html}'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_score_history_chart(scores: list[dict], limit: int = 3) -> None:
    """Render the tall rounded grey tubes filled green from the bottom."""
    if not scores:
        st.markdown('<div class="chat-empty-state">Complete a quiz to see your score trend.</div>', unsafe_allow_html=True)
        return

    slice_scores = list(reversed(scores[:limit]))
    cols = []
    for idx, item in enumerate(slice_scores, start=1):
        pct = max(0, min(100, float(item.get("percentage", item.get("score", 0)))))
        label = html.escape(str(item.get("label") or f"#{idx}"))
        cols.append(
            f'<div class="score-bar-col">'
            f'<div class="score-bar-val">{pct:.0f}%</div>'
            f'<div class="score-bar-track"><div class="score-bar-fill" style="height:{pct}%;"></div></div>'
            f'<div class="score-bar-lbl">{label}</div>'
            f'</div>'
        )
    st.markdown(
        f'<div class="score-chart">{"".join(cols)}</div>',
        unsafe_allow_html=True,
    )


def render_weak_topics_card(topics: list[dict]) -> None:
    target_icon = asset_img_html("icon_target.svg", width=20, height=20, alt="")
    if not topics:
        st.markdown(
            f'<div class="sm-card">'
            f'<div class="sm-section-head">{target_icon}<span>Focus topics</span></div>'
            f'<div style="font-size:0.8rem;color:#6B6790;">No weak topics tracked yet.</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        return

    max_freq = max((int(t.get("frequency", 1)) for t in topics), default=1) or 1
    rows = []
    for t in topics[:6]:
        name = html.escape(str(t.get("topic", "General")))
        freq = int(t.get("frequency", 1))
        pct = max(14, min(100, round((freq / max_freq) * 100)))
        rows.append(
            f'<div class="weak-row">'
            f'<div class="weak-head"><span>{name}</span><span class="weak-pct">{freq} missed</span></div>'
            f'<div class="weak-bar-track"><div class="weak-bar-fill" style="width:{pct}%;"></div></div>'
            f'</div>'
        )
    st.markdown(
        f'<div class="sm-card">'
        f'<div class="sm-section-head">{target_icon}<span>Focus topics</span></div>'
        f'{"".join(rows)}'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_recent_attempts_card(attempts: list[dict]) -> None:
    clock_icon = asset_img_html("icon_clock.svg", width=20, height=20, alt="")
    if not attempts:
        st.markdown(
            f'<div class="sm-card">'
            f'<div class="sm-section-head">{clock_icon}<span>Recent attempts</span></div>'
            f'<div style="font-size:0.8rem;color:#6B6790;">No attempts recorded yet.</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        return

    rows = []
    for att in attempts[:6]:
        title = html.escape(str(att.get("filename") or att.get("title") or "Quiz Session"))
        meta = html.escape(str(att.get("created_at") or att.get("date") or "Just now"))
        score_label = f"{att['score']}/{att['total']} ({att.get('percentage', 0)}%)"
        rows.append(
            f'<div class="attempt-row">'
            f'<div><div class="attempt-title">{title}</div><div class="attempt-meta">{meta}</div></div>'
            f'<span class="attempt-score-pill">{score_label}</span>'
            f'</div>'
        )
    st.markdown(
        f'<div class="sm-card">'
        f'<div class="sm-section-head">{clock_icon}<span>Recent attempts</span></div>'
        f'{"".join(rows)}'
        f'</div>',
        unsafe_allow_html=True,
    )
