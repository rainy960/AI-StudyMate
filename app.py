import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st

from ui.components import (
    format_file_size,
    render_ai_result_bubble,
    render_flashcards,
    render_hero,
    render_page_bubble,
    render_page_jump_pills,
    render_quiz_attempt_card,
    render_quiz_question_card,
    render_quiz_result_card,
    render_status_bubble,
    render_weak_topic_card,
)
from ui.styles import inject_custom_styles
from utils.ai_assistant import (
    ask_pdf_question,
    clear_api_key_locally,
    create_flashcards,
    create_interactive_quiz,
    explain_pdf_concept,
    has_api_key,
    run_study_tool,
    save_api_key_locally,
)
from utils.exporters import export_as_json, export_as_markdown, export_as_txt
from utils.pdf_extractor import extract_text_from_pdf, get_pdf_page_count
from utils.progress_db import get_progress_summary, init_db, save_quiz_attempt

st.set_page_config(
    page_title="AI StudyMate — PDF Reader & Learning Companion",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed",
)

if not st.session_state.get("db_initialized"):
    init_db()
    st.session_state["db_initialized"] = True

inject_custom_styles()
render_hero()


def render_ai_engine_selector(tab_id: str) -> str | None:
    """Require/display Gemini API key across tabs and persist it locally in .env."""
    saved_key = st.session_state.get("gemini_api_key", "").strip()
    if has_api_key(saved_key):
        col_lbl, col_reset = st.columns([3, 1], vertical_alignment="center")
        with col_lbl:
            st.caption("⚡ AI Engine: **Gemini AI + FAISS**")
        with col_reset:
            if st.button("Change Key", key=f"use_local_{tab_id}", use_container_width=True):
                st.session_state.pop("gemini_api_key", None)
                clear_api_key_locally()
                st.rerun()
        return saved_key or None

    entered = st.text_input(
        "🔑 Enter Gemini API Key (saved locally on localhost)",
        type="password",
        placeholder="Paste your Gemini API key once — applies to all AI tabs...",
        key=f"opt_key_{tab_id}",
    ).strip()
    if entered:
        st.session_state["gemini_api_key"] = entered
        save_api_key_locally(entered)
        st.rerun()
    return None

uploaded_files = st.file_uploader(
    "Upload your study PDF(s)",
    type=["pdf"],
    accept_multiple_files=True,
)

if uploaded_files:
    file_map = {f"{f.name} ({format_file_size(f.size)})": f for f in uploaded_files}
    selected_label = (
        list(file_map.keys())[0]
        if len(file_map) == 1
        else st.selectbox("Active PDF document", list(file_map.keys()))
    )
    active_file = file_map[selected_label]
    total_pdf_pages = get_pdf_page_count(active_file)
    file_token = f"{active_file.name}:{active_file.size}"

    col_mode, col_start, col_end, col_btn = st.columns(
        [2.2, 1, 1, 1.4], vertical_alignment="bottom"
    )
    with col_mode:
        extract_mode = st.selectbox(
            "Extraction format",
            ["Plain Text", "Formatted Markdown (pymupdf4llm)"],
        )
    with col_start:
        start_page = int(
            st.number_input(
                "From page",
                min_value=1,
                max_value=total_pdf_pages,
                value=1,
                step=1,
            )
        )
    with col_end:
        end_page = int(
            st.number_input(
                "To page",
                min_value=1,
                max_value=total_pdf_pages,
                value=total_pdf_pages,
                step=1,
            )
        )

    mode_key = "markdown" if extract_mode.startswith("Formatted") else "text"

    with col_btn:
        extract_clicked = st.button(
            "✨ Extract Text", type="primary", use_container_width=True
        )

    if extract_clicked:
        with st.spinner("Extracting & indexing pages..."):
            extracted = extract_text_from_pdf(
                active_file,
                mode=mode_key,
                start_page=start_page,
                end_page=end_page,
            )
            st.session_state.setdefault("docs", {})[file_token] = extracted
            st.session_state.setdefault("docs_by_name", {})[active_file.name] = extracted
            st.session_state.setdefault("chat_pairs", {}).setdefault(file_token, [])
            st.session_state.setdefault("study_results", {}).pop(file_token, None)
            st.session_state.setdefault("active_quizzes", {}).pop(file_token, None)

    extracted_data = st.session_state.get("docs", {}).get(file_token)
    docs_by_name = st.session_state.get("docs_by_name", {})

    if not extracted_data:
        render_status_bubble(
            f"✓ Loaded: {active_file.name}",
            [
                f"📦 {format_file_size(active_file.size)}",
                f"📑 {total_pdf_pages} total pages",
            ],
        )
    else:
        total_extracted = len(extracted_data)
        total_chars = sum(len(p["text"]) for p in extracted_data)
        base_name = active_file.name.rsplit(".", 1)[0]

        render_status_bubble(
            f"✓ {active_file.name} — Ready",
            [
                f"📦 {format_file_size(active_file.size)}",
                f"📑 {total_extracted}/{total_pdf_pages} pages",
                f"🔤 {total_chars:,} chars",
            ],
        )

        tab_reader, tab_chat, tab_study, tab_progress = st.tabs(
            [
                "📄 Document Reader",
                "💬 AI Chat Q&A",
                "🧠 Study & Quiz",
                "📊 Progress Tracker",
            ]
        )

        with tab_reader:
            search_query = st.text_input(
                "Filter pages by keyword",
                placeholder="Type a keyword to filter & highlight...",
                label_visibility="collapsed",
            ).strip()

            col_txt, col_md, col_json = st.columns(3)
            with col_txt:
                st.download_button(
                    "⬇ Export .txt",
                    data=export_as_txt(extracted_data),
                    file_name=f"{base_name}_extracted.txt",
                    mime="text/plain",
                )
            with col_md:
                st.download_button(
                    "⬇ Export .md",
                    data=export_as_markdown(extracted_data, title=base_name),
                    file_name=f"{base_name}_extracted.md",
                    mime="text/markdown",
                )
            with col_json:
                st.download_button(
                    "⬇ Export .json",
                    data=export_as_json(extracted_data, active_file.name),
                    file_name=f"{base_name}_extracted.json",
                    mime="application/json",
                )

            filtered_pages = [
                p
                for p in extracted_data
                if not search_query or search_query.lower() in p["text"].lower()
            ]

            render_page_jump_pills(filtered_pages)

            if not filtered_pages:
                st.info("No pages matched your filter keyword.")
            else:
                st.markdown(
                    f'<div class="results-summary"><span>Showing {len(filtered_pages)} of {total_extracted} extracted pages</span></div>',
                    unsafe_allow_html=True,
                )
                for page_data in filtered_pages:
                    render_page_bubble(page_data, search_query)

        with tab_chat:
            active_api_key = render_ai_engine_selector("chat")
            col_scope, col_clear = st.columns([3, 1], vertical_alignment="center")
            with col_scope:
                search_all = st.checkbox(
                    "Search all extracted PDFs",
                    value=len(docs_by_name) > 1,
                    disabled=len(docs_by_name) <= 1,
                )

            chat_pairs = st.session_state.setdefault("chat_pairs", {}).setdefault(file_token, [])
            with col_clear:
                if chat_pairs and st.button("🗑 Clear Chat", key="clear_chat_btn", use_container_width=True):
                    st.session_state["chat_pairs"][file_token] = []
                    st.rerun()

            question = st.chat_input("Ask anything about your PDF(s)...")
            if question:
                with st.spinner("Searching FAISS index with Gemini..."):
                    try:
                        answer = ask_pdf_question(
                            extracted_data,
                            question,
                            filename=active_file.name,
                            docs_map=docs_by_name if search_all and docs_by_name else None,
                            api_key=active_api_key,
                        )
                    except Exception as exc:
                        answer = f"⚠️ {exc}"
                chat_pairs.insert(0, {"question": question, "answer": answer})
                st.rerun()

            for pair in chat_pairs:
                with st.chat_message("user"):
                    st.markdown(pair["question"])
                with st.chat_message("assistant"):
                    st.markdown(pair["answer"])

        with tab_study:
            study_api_key = render_ai_engine_selector("study")

            tools = [
                ("📝 Summarize", "Summarize PDF"),
                ("🎯 Key Points", "Key Points & Formulas"),
                ("🗂 Flashcards", "Flashcards"),
                ("✍️ Short Q&A", "Short-Answer Questions"),
            ]
            cols = st.columns(len(tools) + 1)
            for col, (btn_label, tool_name) in zip(cols[:-1], tools):
                with col:
                    if st.button(btn_label, key=f"tool_{tool_name}", use_container_width=True):
                        if tool_name == "Flashcards":
                            with st.spinner("Generating Flashcards with Gemini..."):
                                try:
                                    cards = create_flashcards(
                                        extracted_data,
                                        filename=active_file.name,
                                        limit=8,
                                        api_key=study_api_key,
                                    )
                                    st.session_state.setdefault("flashcard_sets", {})[file_token] = cards
                                    st.session_state.setdefault("study_view", {})[file_token] = "flashcards"
                                except Exception as exc:
                                    st.error(f"⚠️ {exc}")
                        else:
                            with st.spinner(f"Generating {tool_name}..."):
                                try:
                                    result = run_study_tool(
                                        extracted_data,
                                        tool_name,
                                        filename=active_file.name,
                                        api_key=study_api_key,
                                    )
                                    st.session_state.setdefault("study_results", {})[file_token] = (
                                        tool_name,
                                        result,
                                    )
                                    st.session_state.setdefault("study_view", {})[file_token] = "tool"
                                except Exception as exc:
                                    st.error(f"⚠️ {exc}")

            with cols[-1]:
                if st.button("❓ New Quiz", key=f"new_quiz_{file_token}", use_container_width=True):
                    with st.spinner("Generating Quiz with Gemini..."):
                        try:
                            quiz_items = create_interactive_quiz(
                                extracted_data,
                                filename=active_file.name,
                                num_questions=5,
                                api_key=study_api_key,
                            )
                            seq = st.session_state.get("quiz_seq", 0) + 1
                            st.session_state["quiz_seq"] = seq
                            quiz_id = f"{file_token}:{seq}"
                            st.session_state.setdefault("active_quizzes", {})[file_token] = {
                                "id": quiz_id,
                                "items": quiz_items,
                            }
                            st.session_state.pop(f"quiz_submitted_{file_token}", None)
                            st.session_state.setdefault("study_view", {})[file_token] = "quiz"
                        except Exception as exc:
                            st.error(f"⚠️ {exc}")

            col_concept_in, col_concept_btn = st.columns([3, 1], vertical_alignment="bottom")
            with col_concept_in:
                concept_query = st.text_input(
                    "Explain a tough concept simply with examples",
                    placeholder="e.g., Pumping Lemma, DFA Minimization...",
                    key=f"concept_in_{file_token}",
                ).strip()
            with col_concept_btn:
                if st.button("💡 Explain", key=f"explain_btn_{file_token}", use_container_width=True):
                    if concept_query:
                        with st.spinner("Generating explanation with Gemini..."):
                            try:
                                explanation = explain_pdf_concept(
                                    extracted_data,
                                    concept_query,
                                    filename=active_file.name,
                                    docs_map=docs_by_name if len(docs_by_name) > 1 else None,
                                    api_key=study_api_key,
                                )
                                st.session_state.setdefault("study_results", {})[file_token] = (
                                    f"Simple Explanation: {concept_query}",
                                    explanation,
                                )
                                st.session_state.setdefault("study_view", {})[file_token] = "tool"
                            except Exception as exc:
                                st.error(f"⚠️ {exc}")

            active_view = st.session_state.get("study_view", {}).get(file_token)
            saved_study = st.session_state.get("study_results", {}).get(file_token)
            saved_cards = st.session_state.get("flashcard_sets", {}).get(file_token)
            if active_view == "flashcards" and saved_cards is not None:
                render_flashcards(saved_cards)
            elif active_view == "tool" and saved_study:
                render_ai_result_bubble(saved_study[0], saved_study[1])

            active_quiz = st.session_state.get("active_quizzes", {}).get(file_token)
            if isinstance(active_quiz, list):
                active_quiz = {"id": f"{file_token}:0", "items": active_quiz}
                st.session_state["active_quizzes"][file_token] = active_quiz
            if active_view == "quiz" and active_quiz:
                quiz_id = active_quiz["id"]
                quiz_items = active_quiz["items"]
                submitted_ids = st.session_state.setdefault("submitted_quiz_ids", set())
                already_submitted = quiz_id in submitted_ids

                if not already_submitted:
                    with st.form(key=f"quiz_form_{quiz_id}"):
                        st.markdown(
                            f'<div class="quiz-banner">'
                            f'<span>📝 {len(quiz_items)} Questions • Multiple Choice</span>'
                            f'<span>Auto-graded &amp; saved once to SQLite</span>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                        user_choices: list[str | None] = []
                        for i, q in enumerate(quiz_items):
                            render_quiz_question_card(
                                i + 1, q["question"], q["topic"], q["filename"], q["page"]
                            )
                            choice = st.radio(
                                f"Select answer for Q{i + 1}",
                                q["options"],
                                index=None,
                                horizontal=True,
                                key=f"q_radio_{quiz_id}_{i}",
                                label_visibility="collapsed",
                            )
                            user_choices.append(choice)
                        submitted = st.form_submit_button("✅ Submit Quiz & Save Score", use_container_width=True)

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
                        save_quiz_attempt(active_file.name, results_payload)
                        st.session_state.pop("progress_cache", None)
                        st.session_state[f"quiz_submitted_{file_token}"] = results_payload
                        st.rerun()

                saved_submission = st.session_state.get(f"quiz_submitted_{file_token}")
                if already_submitted and saved_submission:
                    correct_cnt = sum(1 for r in saved_submission if r["is_correct"])
                    total_cnt = len(saved_submission)
                    render_status_bubble(
                        f"✓ Quiz Submitted & Saved: {correct_cnt}/{total_cnt} Correct",
                        [
                            f"🎯 {round((correct_cnt / total_cnt) * 100, 1)}% Score",
                            "🔒 Duplicate submit locked",
                        ],
                    )
                    for i, r in enumerate(saved_submission, start=1):
                        render_quiz_result_card(i, r)

        with tab_progress:
            summary = st.session_state.get("progress_cache")
            if summary is None:
                summary = get_progress_summary()
                st.session_state["progress_cache"] = summary
            quiz_word = "Quiz" if summary["total_quizzes"] == 1 else "Quizzes"
            render_status_bubble(
                "📊 Learning Progress Tracker (SQLite)",
                [
                    f"📝 {summary['total_quizzes']} {quiz_word}",
                    f"📈 {summary['avg_score']}% Avg",
                    f"🏆 {summary['best_score']}% Best",
                ],
            )

            if summary["total_quizzes"] == 0:
                st.info("No quiz attempts saved yet. Take an Interactive Quiz in the **Study & Quiz** tab to track your scores and weak topics!")
            else:
                st.subheader("⚠️ Weak Areas to Practice")
                if not summary["weak_topics"]:
                    st.success("No weak topics recorded yet — great accuracy!")
                else:
                    for wt in summary["weak_topics"]:
                        render_weak_topic_card(
                            wt["topic"],
                            wt["accuracy"],
                            wt["mistakes"],
                            wt["attempts"],
                        )

                st.subheader("🕒 Recent Quiz Attempts")
                for attempt in summary["recent_attempts"]:
                    render_quiz_attempt_card(
                        attempt["filename"],
                        attempt["score"],
                        attempt["total"],
                        attempt["percentage"],
                        attempt["created_at"],
                    )
