import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
from streamlit_option_menu import option_menu

from backend.config import get_settings
from backend.db import get_progress_summary, init_db, save_quiz_attempt
from backend.exporters import export_as_json, export_as_markdown, export_as_txt
from backend.pdf_processor import extract_and_chunk, extract_pages, get_page_count
from backend.quiz import generate_flashcards, generate_mcq_quiz
from backend.rag import answer as rag_answer
from backend.summary import generate_study_content, summarize_pages
from backend.vector_store import build_index, make_doc_id
from frontend.components import (
    format_file_size,
    format_page_count,
    render_chat_bubble,
    render_flashcards,
    render_metric_card,
    render_page_bubble,
    render_page_bubbles_batch,
    render_page_jump_pills,
    render_quiz_question_card,
    render_quiz_result_card,
    render_recent_attempts_card,
    render_score_history_chart,
    render_sidebar_bottom,
    render_sidebar_file_card,
    render_sidebar_wordmark,
    render_slim_header,
    render_tab_banner,
    render_weak_topics_card,
    render_welcome_card,
)
from frontend.styles import inject_custom_styles
from ui.assets import asset_img_html
from ui.cat import cat_img_html

st.set_page_config(
    page_title="AI StudyMate",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner=False, max_entries=16)
def cached_page_count(pdf_bytes: bytes) -> int:
    return get_page_count(pdf_bytes)


@st.cache_data(show_spinner=False, max_entries=16)
def cached_extract_pages(pdf_bytes: bytes, mode: str) -> list[dict]:
    return extract_pages(pdf_bytes, mode=mode)


@st.cache_data(show_spinner=False, max_entries=16)
def cached_extract_and_chunk(pdf_bytes: bytes, source_name: str) -> list[dict]:
    return extract_and_chunk(pdf_bytes, source_name=source_name)


@st.cache_data(show_spinner=False, max_entries=32)
def cached_make_doc_id(pdf_bytes: bytes) -> str:
    return make_doc_id(pdf_bytes)


@st.cache_resource(show_spinner=False)
def cached_init_db() -> bool:
    init_db()
    return True


@st.cache_data(show_spinner=False, ttl=30)
def cached_settings():
    return get_settings()


@st.cache_data(show_spinner=False, max_entries=32)
def cached_summary(doc_key: str, pages: list[dict], filename: str) -> str:
    return summarize_pages(pages, filename=filename)


@st.cache_data(show_spinner=False, max_entries=32)
def cached_study_content(doc_key: str, mode: str, pages: list[dict], filename: str) -> str:
    return generate_study_content(pages, mode, filename=filename)


@st.cache_data(show_spinner=False, max_entries=32)
def cached_flashcards(doc_key: str, pages: list[dict], filename: str, limit: int = 8) -> list[dict]:
    return generate_flashcards(pages, filename=filename, limit=limit)


@st.cache_data(show_spinner=False, max_entries=64)
def cached_rag_answer(question: str, target_ids: tuple[str, ...], allow_api_fallback: bool) -> str:
    return rag_answer(
        question,
        list(target_ids),
        allow_general_fallback=allow_api_fallback,
    )


cached_init_db()
settings = cached_settings()
inject_custom_styles()

# ==================== SIDEBAR ====================
with st.sidebar:
    render_sidebar_wordmark()

    uploaded_files = st.file_uploader(
        "Upload PDF",
        type=["pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    extract_clicked = st.button(
        "✦ Extract Text",
        type="primary" if uploaded_files else "secondary",
        use_container_width=True,
        disabled=not bool(uploaded_files),
    )

    active_file = None
    pdf_bytes = b""
    total_pdf_pages = 0
    file_token = ""

    if uploaded_files:
        file_map = {f"{f.name} ({format_file_size(f.size)})": f for f in uploaded_files}
        selected_label = (
            list(file_map.keys())[0]
            if len(file_map) == 1
            else st.selectbox("Active PDF", list(file_map.keys()), label_visibility="collapsed")
        )
        active_file = file_map[selected_label]
        pdf_bytes = active_file.getvalue()
        total_pdf_pages = cached_page_count(pdf_bytes)
        doc_id = cached_make_doc_id(pdf_bytes)
        file_token = f"{active_file.name}:{active_file.size}:{doc_id[:12]}"

        # Auto-index on upload (skips automatically if doc_id is already in ./chroma_db)
        if doc_id not in st.session_state.setdefault("indexed_doc_ids", set()):
            upload_chunks = cached_extract_and_chunk(pdf_bytes, source_name=active_file.name)
            if upload_chunks:
                build_index(upload_chunks, doc_id)
                st.session_state["indexed_doc_ids"].add(doc_id)
                st.session_state.setdefault("doc_ids", {})[file_token] = doc_id
            else:
                st.session_state.setdefault("empty_pdf_flags", {})[file_token] = True

        render_sidebar_file_card(
            active_file.name,
            format_file_size(active_file.size),
            total_pdf_pages,
        )

    with st.expander("Extraction format", expanded=False):
        fmt_choice = st.radio(
            "Extraction format",
            ["Markdown (Preserves headings)", "Plain text"],
            index=1,
            label_visibility="collapsed",
        )
    mode_key = "markdown" if fmt_choice.startswith("Markdown") else "text"

    search_all = st.toggle("Search all PDFs", value=False)

    if extract_clicked and active_file is not None:
        with st.spinner("Extracting & indexing into ChromaDB..."):
            chunks = cached_extract_and_chunk(pdf_bytes, source_name=active_file.name)
            if not chunks:
                st.session_state.setdefault("empty_pdf_flags", {})[file_token] = True
                st.session_state.get("docs", {}).pop(file_token, None)
            else:
                st.session_state.setdefault("empty_pdf_flags", {})[file_token] = False
                extracted = cached_extract_pages(pdf_bytes, mode=mode_key)
                build_index(chunks, doc_id)
                st.session_state.setdefault("indexed_doc_ids", set()).add(doc_id)

                st.session_state.setdefault("docs", {})[file_token] = extracted
                st.session_state.setdefault("chunks", {})[file_token] = chunks
                st.session_state.setdefault("doc_ids", {})[file_token] = doc_id
                st.session_state.setdefault("docs_by_name", {})[active_file.name] = extracted
                st.session_state.setdefault("chat_pairs", {}).setdefault(file_token, [])
                st.session_state.setdefault("study_results", {}).pop(file_token, None)
                st.session_state.setdefault("flashcard_sets", {}).pop(file_token, None)
                st.session_state.setdefault("summary_view", {}).pop(file_token, None)
                st.session_state.setdefault("active_quizzes", {}).pop(file_token, None)
                st.session_state["active_tab"] = "Reader"
                st.session_state["force_tab_reset"] = True
                st.caption(f"Extracted {len(chunks)} chunks & indexed.")

    has_sidebar_doc = bool(active_file and st.session_state.get("docs", {}).get(file_token))
    render_sidebar_bottom(has_active_doc=has_sidebar_doc)


# ==================== MAIN CONTENT ====================
if not active_file:
    render_slim_header("No document selected", "Waiting for PDF", is_ready=False)
    render_welcome_card()
    st.stop()

extracted_data = st.session_state.get("docs", {}).get(file_token)
active_doc_id = st.session_state.get("doc_ids", {}).get(file_token)
all_doc_ids = list(st.session_state.get("doc_ids", {}).values())

render_slim_header(
    active_file.name,
    "Ready" if extracted_data else "Waiting for PDF",
    is_ready=bool(extracted_data),
)

if st.session_state.get("empty_pdf_flags", {}).get(file_token):
    st.warning(
        "This PDF appears to be empty or a scanned image with no extractable text. "
        "Please upload a text-based PDF."
    )
    st.stop()

if not extracted_data:
    render_welcome_card()
    st.stop()

total_extracted = len(extracted_data)
base_name = active_file.name.rsplit(".", 1)[0]

TAB_OPTIONS = ["Reader", "Chat", "Summary", "Quiz", "Progress"]
if st.session_state.get("last_active_file_token") != file_token:
    st.session_state["last_active_file_token"] = file_token
    st.session_state["active_tab"] = "Reader"
    st.session_state["force_tab_reset"] = True

st.session_state.setdefault("active_tab", "Reader")
if st.session_state["active_tab"] not in TAB_OPTIONS:
    st.session_state["active_tab"] = "Reader"

manual_idx = 0 if st.session_state.pop("force_tab_reset", False) else None
current_idx = TAB_OPTIONS.index(st.session_state["active_tab"])

selected_tab = option_menu(
    menu_title=None,
    options=TAB_OPTIONS,
    icons=["book", "chat-dots", "list-ul", "trophy", "bar-chart-fill"],
    default_index=current_idx,
    manual_select=manual_idx,
    orientation="horizontal",
    key="main_nav_tab",
    styles={
        "container": {
            "padding": "5px",
            "background-color": "#FFFFFF",
            "border-radius": "999px",
            "border": "1px solid #E9E3FF",
            "box-shadow": "0 6px 20px rgba(109, 63, 224, 0.10)",
            "margin": "0 0 0.75rem 0",
        },
        "icon": {"color": "#1B1650", "font-size": "15px"},
        "nav-link": {
            "font-family": "Nunito, sans-serif",
            "font-size": "14px",
            "font-weight": "700",
            "color": "#1B1650",
            "border-radius": "999px",
            "padding": "7px 12px",
            "margin": "0 2px",
            "white-space": "nowrap",
        },
        "nav-link-selected": {
            "background": "linear-gradient(135deg, #E9E3FF 0%, #D9D0FF 100%)",
            "color": "#1B1650",
            "font-weight": "800",
            "icon-color": "#6D3FE0",
        },
    },
)
if manual_idx is None and selected_tab in TAB_OPTIONS:
    st.session_state["active_tab"] = selected_tab

active_nav = st.session_state["active_tab"]

# ==================== TAB 1: READER ====================
if active_nav == "Reader":
    render_tab_banner(
        "reading_books",
        "Document Reader",
        "Browse pages, filter live by keyword, and export clean notes.",
        faded_icon="icon_doc.svg",
    )
    @st.fragment
    def render_reader_fragment() -> None:
        col_search, col_export = st.columns([4, 1], vertical_alignment="center")
        with col_search:
            search_query = (
                st.text_input(
                    "Search within document",
                    type="search",
                    live=True,
                    placeholder="Search within document...",
                    key=f"reader_search_{file_token}",
                    label_visibility="collapsed",
                )
                or ""
            ).strip()
        with col_export:
            with st.popover("Export", use_container_width=True):
                st.download_button(
                    "Export as Markdown (.md)",
                    data=export_as_markdown(extracted_data, title=base_name),
                    file_name=f"{base_name}_extracted.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
                st.download_button(
                    "Export as Text (.txt)",
                    data=export_as_txt(extracted_data),
                    file_name=f"{base_name}_extracted.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
                st.download_button(
                    "Export as JSON (.json)",
                    data=export_as_json(extracted_data, active_file.name),
                    file_name=f"{base_name}_extracted.json",
                    mime="application/json",
                    use_container_width=True,
                )

        filtered_pages = [
            p
            for p in extracted_data
            if not search_query or search_query.lower() in p["text"].lower()
        ]
        render_page_jump_pills(filtered_pages)
        if not filtered_pages:
            st.info("No pages matched your search.")
        else:
            render_page_bubbles_batch(filtered_pages, search_query)

    render_reader_fragment()

# ==================== TAB 2: CHAT ====================
elif active_nav == "Chat":
    render_tab_banner(
        "chatting",
        "Study Chat",
        "Ask questions — answers come with exact PDF page citations.",
        faded_icon="icon_bulb.svg",
    )
    chat_pairs = st.session_state.setdefault("chat_pairs", {}).setdefault(file_token, [])

    with st.container(border=True):
        col_chat_hdr, col_fallback, col_clear = st.columns([2.6, 1.8, 1], vertical_alignment="center")
        with col_chat_hdr:
            st.markdown(
                '<div style="font-size:0.8rem;font-weight:500;color:#6F6E69;">Ask questions about your PDF</div>',
                unsafe_allow_html=True,
            )
        with col_fallback:
            allow_api_fallback = st.toggle(
                "Web/API fallback",
                value=False,
                key="allow_api_fallback_toggle",
                help="If not found in the uploaded PDF, answer using the LLM API.",
            )
        with col_clear:
            if st.button("Clear chat", key="clear_chat_btn", use_container_width=True, disabled=not bool(chat_pairs)):
                st.session_state["chat_pairs"][file_token] = []
                st.rerun()

        st.markdown('<hr style="margin:0.4rem 0 0.6rem 0;border:none;border-top:1px solid #E7E5E0;"/>', unsafe_allow_html=True)

        with st.container(height=255, border=False):
            if not chat_pairs:
                st.markdown(
                    '<div class="chat-empty-state">Start a conversation about your PDF.</div>',
                    unsafe_allow_html=True,
                )
            else:
                for pair in reversed(chat_pairs):
                    render_chat_bubble("user", pair["question"])
                    render_chat_bubble("assistant", pair["answer"])

        st.markdown('<hr style="margin:0.5rem 0 0.65rem 0;border:none;border-top:1px solid #E7E5E0;"/>', unsafe_allow_html=True)

        with st.form("chat_box_form", clear_on_submit=True, border=False):
            col_in, col_send = st.columns([5, 1.1], vertical_alignment="center")
            with col_in:
                question = st.text_input(
                    "Ask a question",
                    placeholder="Ask about a topic, formula, or specific page...",
                    label_visibility="collapsed",
                ).strip()
            with col_send:
                send_clicked = st.form_submit_button("Send ↑", use_container_width=True)

        if send_clicked and question:
            with st.spinner("Searching ChromaDB & generating grounded answer..."):
                try:
                    target_ids = (
                        all_doc_ids
                        if (search_all and all_doc_ids)
                        else ([active_doc_id] if active_doc_id else [])
                    )
                    answer = cached_rag_answer(
                        question,
                        tuple(target_ids),
                        allow_api_fallback,
                    )
                except Exception as exc:
                    answer = f"Error: {exc}"
            chat_pairs.insert(0, {"question": question, "answer": answer})
            st.rerun()

# ==================== TAB 3: SUMMARY ====================
elif active_nav == "Summary":
    render_tab_banner(
        "writing",
        "Notes & Flashcards",
        "Generate concise summaries, key points, flashcards, and short Q&A.",
        faded_icon="icon_cap.svg",
    )
    col_seg, col_gen = st.columns([4, 1], vertical_alignment="center")
    with col_seg:
        summary_mode = st.radio(
            "Study Mode",
            ["Summary", "Key Points", "Flashcards", "Short Q&A"],
            horizontal=True,
            label_visibility="collapsed",
        )

    with col_gen:
        gen_clicked = st.button("Generate", type="primary", use_container_width=True)

    if gen_clicked:
        if summary_mode == "Flashcards":
            with st.spinner("Generating flashcards..."):
                try:
                    cards = cached_flashcards(file_token, extracted_data, filename=active_file.name, limit=8)
                    st.session_state.setdefault("flashcard_sets", {})[file_token] = cards
                    st.session_state.setdefault("summary_view", {})[file_token] = "flashcards"
                except Exception as exc:
                    st.error(f"Error: {exc}")
        elif summary_mode == "Summary":
            with st.spinner("Generating summary..."):
                try:
                    result = cached_summary(file_token, extracted_data, filename=active_file.name)
                    st.session_state.setdefault("study_results", {})[file_token] = (
                        "Document Summary",
                        result,
                    )
                    st.session_state.setdefault("summary_view", {})[file_token] = "text"
                except Exception as exc:
                    st.error(f"Error: {exc}")
        else:
            tool_map = {
                "Key Points": "Key Points & Formulas",
                "Short Q&A": "Short-Answer Questions",
            }
            mapped_tool = tool_map[summary_mode]
            with st.spinner(f"Generating {summary_mode}..."):
                try:
                    result = cached_study_content(
                        file_token, mapped_tool, extracted_data, filename=active_file.name
                    )
                    st.session_state.setdefault("study_results", {})[file_token] = (
                        summary_mode,
                        result,
                    )
                    st.session_state.setdefault("summary_view", {})[file_token] = "text"
                except Exception as exc:
                    st.error(f"Error: {exc}")

    active_sum_view = st.session_state.get("summary_view", {}).get(file_token)
    saved_cards = st.session_state.get("flashcard_sets", {}).get(file_token)
    saved_study = st.session_state.get("study_results", {}).get(file_token)

    if active_sum_view == "flashcards" and saved_cards is not None:
        render_flashcards(saved_cards)
    elif active_sum_view == "text" and saved_study:
        with st.container(border=True):
            st.markdown(f"**{saved_study[0]}**")
            st.markdown(saved_study[1])
    else:
        st.markdown(
            '<div class="sm-card">'
            '<div style="font-size:0.84rem;color:#6F6E69;">'
            "Select a mode above and click <strong>Generate</strong> to create summaries, key points, flashcards, or short Q&amp;A."
            "</div>"
            "</div>",
            unsafe_allow_html=True,
        )

# ==================== TAB 4: QUIZ ====================
elif active_nav == "Quiz":
    render_tab_banner(
        "thinking",
        "Practice Quiz",
        "Test your understanding with PDF-grounded MCQs.",
        faded_icon="icon_target.svg",
    )
    col_q_count, col_q_spacer, col_q_btn = st.columns([1.2, 2.8, 1.2], vertical_alignment="center")
    with col_q_count:
        q_count = st.selectbox("Questions", [3, 5], index=1, label_visibility="collapsed")
    with col_q_btn:
        new_quiz_clicked = st.button("New Quiz", key=f"new_quiz_{file_token}", use_container_width=True)

    if new_quiz_clicked:
        with st.spinner("Generating quiz..."):
            try:
                quiz_items = generate_mcq_quiz(
                    extracted_data, filename=active_file.name, num_questions=int(q_count)
                )
                seq = st.session_state.get("quiz_seq", 0) + 1
                st.session_state["quiz_seq"] = seq
                quiz_id = f"{file_token}:{seq}"
                st.session_state.setdefault("active_quizzes", {})[file_token] = {
                    "id": quiz_id,
                    "items": quiz_items,
                }
                st.session_state.pop(f"quiz_submitted_{file_token}", None)
            except Exception as exc:
                st.error(f"Error: {exc}")

    active_quiz = st.session_state.get("active_quizzes", {}).get(file_token)
    if isinstance(active_quiz, list):
        active_quiz = {"id": f"{file_token}:0", "items": active_quiz}
        st.session_state["active_quizzes"][file_token] = active_quiz

    if not active_quiz:
        st.markdown(
            '<div class="sm-card">'
            '<div style="font-size:0.84rem;color:#6F6E69;">'
            "Click <strong>New Quiz</strong> to generate an interactive multiple-choice quiz grounded in your PDF."
            "</div>"
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        quiz_id = active_quiz["id"]
        quiz_items = active_quiz["items"]
        submitted_ids = st.session_state.setdefault("submitted_quiz_ids", set())
        already_submitted = quiz_id in submitted_ids

        if not already_submitted:
            with st.form(key=f"quiz_form_{quiz_id}"):
                user_choices: list[str | None] = []
                for i, q in enumerate(quiz_items):
                    render_quiz_question_card(
                        i + 1,
                        len(quiz_items),
                        q["question"],
                        f'{q["topic"]} · {q["filename"]} (p. {q["page"]})',
                    )
                    choice = st.radio(
                        f"Answer Q{i + 1}",
                        q["options"],
                        index=None,
                        key=f"q_radio_{quiz_id}_{i}",
                        label_visibility="collapsed",
                    )
                    user_choices.append(choice)
                submitted = st.form_submit_button("Submit Quiz", use_container_width=True)

            if submitted and quiz_id not in submitted_ids:
                submitted_ids.add(quiz_id)
                results_payload = []
                for q, choice in zip(quiz_items, user_choices):
                    results_payload.append(
                        {
                            "topic": q["topic"],
                            "is_correct": choice == q["answer"],
                            "question": q["question"],
                            "chosen": choice,
                            "answer": q["answer"],
                            "explanation": q["explanation"],
                            "page": q["page"],
                            "filename": q["filename"],
                        }
                    )
                save_quiz_attempt(active_file.name, results_payload, doc_id=active_doc_id or "")
                st.session_state.setdefault("progress_cache_by_doc", {}).pop(active_doc_id or file_token, None)
                st.session_state[f"quiz_submitted_{file_token}"] = results_payload
                st.rerun()

        saved_submission = st.session_state.get(f"quiz_submitted_{file_token}")
        if already_submitted and saved_submission:
            correct_cnt = sum(1 for r in saved_submission if r["is_correct"])
            total_cnt = len(saved_submission)
            pct = round((correct_cnt / total_cnt) * 100, 1) if total_cnt else 0.0
            good_score = pct >= 60.0
            result_cat = cat_img_html(
                "holding_chart" if good_score else "sitting_books",
                size=74,
                alt="Quiz result cat",
            )
            result_msg = (
                "Paw-some job! Keep up the momentum."
                if good_score
                else "Nice try! Review the missed topics and try again."
            )
            st.markdown(
                f'<div class="sm-card">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap;">'
                f'<div style="display:flex;align-items:center;gap:0.85rem;">'
                f'{result_cat}'
                f'<div><div style="font-size:1.02rem;font-weight:800;color:#1B1650;">Quiz Complete</div>'
                f'<div style="font-size:0.8rem;color:#6B6790;">{result_msg}</div></div>'
                f'</div>'
                f'<div style="font-size:1.2rem;font-weight:800;background:{"#E3F7E0" if good_score else "#FFF4E0"};color:{"#216E26" if good_score else "#9A5B00"};border:1px solid {"#7ED87A" if good_score else "#FFC61A"};border-radius:999px;padding:0.25rem 0.9rem;">{correct_cnt}/{total_cnt} ({pct}%)</div>'
                f"</div></div>",
                unsafe_allow_html=True,
            )
            for i, r in enumerate(saved_submission, start=1):
                src_note = f"Source: {r['filename']} · p. {r['page']}"
                exp_text = f"{r['explanation']} ({src_note})" if r.get("explanation") else src_note
                render_quiz_result_card(
                    r["is_correct"],
                    f"Q{i}: {r['question']}",
                    r["chosen"] or "Not answered",
                    r["answer"],
                    exp_text,
                )

# ==================== TAB 5: PROGRESS ====================
elif active_nav == "Progress":
    prog_cache_key = active_doc_id or file_token
    prog_cache = st.session_state.setdefault("progress_cache_by_doc", {})
    summary = prog_cache.get(prog_cache_key)
    if summary is None:
        summary = get_progress_summary(doc_id=active_doc_id, pdf_name=active_file.name)
        prog_cache[prog_cache_key] = summary

    if summary["total_quizzes"] == 0:
        sleeping_cat = cat_img_html("sitting_books", size=90, alt="StudyMate cat")
        st.markdown(
            f'<div class="sm-card" style="text-align:center;padding:2rem 1.5rem;">'
            f'<div style="display:flex;justify-content:center;margin-bottom:0.45rem;">{sleeping_cat}</div>'
            f'<div style="font-size:1.05rem;font-weight:800;color:#1B1650;margin-bottom:0.45rem;">No quiz data yet</div>'
            f'<div style="font-size:0.85rem;color:#6B6790;">'
            "Complete a quiz in the <strong>Quiz</strong> tab to see your score history and focus topics."
            "</div>"
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        render_tab_banner(
            "holding_chart",
            "Learning Progress",
            "Track quiz scores, focus topics, and recent study sessions.",
            faded_icon="icon_chart.svg",
        )
        c1, c2, c3 = st.columns(3)
        with c1:
            render_metric_card(
                "Total Attempts",
                str(summary["total_quizzes"]),
                "Saved in studymate.db",
                icon_file="icon_check.svg",
                sub_icon_file="icon_up_arrow.svg",
            )
        with c2:
            render_metric_card(
                "Average Score",
                f"{summary['avg_score']}%",
                f"Best: {summary['best_score']}%",
                icon_file="icon_star.svg",
                sub_icon_file="icon_trophy.svg",
            )
        with c3:
            render_metric_card(
                "Active Document",
                format_page_count(total_extracted),
                active_file.name,
                icon_file="icon_doc_green.svg",
            )

        st.markdown('<div style="height:0.9rem;"></div>', unsafe_allow_html=True)

        with st.container(border=True):
            col_sh_title, col_sh_sel = st.columns([3, 1.4], vertical_alignment="center")
            with col_sh_title:
                chart_icon = asset_img_html("icon_chart.svg", width=22, height=22, alt="")
                st.markdown(
                    f'<div class="sm-section-head">{chart_icon}<span>Score History</span></div>',
                    unsafe_allow_html=True,
                )
            with col_sh_sel:
                attempt_opt = st.selectbox(
                    "Attempts",
                    ["Last 3 Attempts", "Last 5 Attempts", "Last 10 Attempts", "All Attempts"],
                    index=0,
                    label_visibility="collapsed",
                    key="score_history_limit",
                )
            limit_map = {
                "Last 3 Attempts": 3,
                "Last 5 Attempts": 5,
                "Last 10 Attempts": 10,
                "All Attempts": len(summary["recent_attempts"]),
            }
            render_score_history_chart(summary["recent_attempts"], limit=limit_map[attempt_opt])

        st.markdown('<div style="height:0.55rem;"></div>', unsafe_allow_html=True)

        col_weak, col_recent = st.columns(2)
        with col_weak:
            render_weak_topics_card(summary["weak_topics"])
        with col_recent:
            render_recent_attempts_card(summary["recent_attempts"])
