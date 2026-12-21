import streamlit as st


def inject_custom_styles() -> None:
    """Inject modern glassmorphic bubble UI styles, ambient background, and accessible animations."""
    st.markdown(
        """
        <style>

        :root {
            color-scheme: dark;
            --text-color: #f8fafc;
            --background-color: #070b14;
            --secondary-background-color: #0f172a;
            --primary-color: #6366f1;
            --in-oklab: ;
            --bg-base: #070b14;
            --bg-bubble: rgba(20, 30, 54, 0.66);
            --bg-bubble-hover: rgba(28, 41, 72, 0.78);
            --border-subtle: rgba(148, 163, 184, 0.2);
            --border-glow: rgba(99, 102, 241, 0.5);
            --text-primary: #f8fafc;
            --text-secondary: #cbd5e1;
            --text-muted: #94a3b8;
            --accent-1: #6366f1;
            --accent-2: #06b6d4;
            --success-bg: rgba(16, 185, 129, 0.14);
            --success-border: rgba(52, 211, 153, 0.42);
            --success-text: #6ee7b7;
        }

        @supports (background: linear-gradient(in oklab, white, black)) {
            :root {
                --in-oklab: in oklab;
            }
        }

        html, body, [class*="css"] {
            font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            color: var(--text-primary);
        }

        /* Ensure high-contrast text even when browser/Streamlit is in Light Mode */
        .stApp p,
        .stApp li,
        .stApp h1,
        .stApp h2,
        .stApp h3,
        .stApp h4,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li,
        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p,
        [data-testid="stCheckbox"] label,
        [data-testid="stCheckbox"] p,
        [data-testid="stCheckbox"] span,
        [data-testid="stRadio"] label,
        [data-testid="stRadio"] p,
        [data-testid="stRadio"] span {
            color: var(--text-primary) !important;
        }

        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p {
            color: var(--text-secondary) !important;
        }

        /* Dark selectbox & dropdown menu regardless of Light/Dark mode */
        [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
        [data-testid="stSelectbox"] div[data-baseweb="select"] span,
        [data-testid="stSelectbox"] div[data-baseweb="select"] input {
            color: var(--text-primary) !important;
            background-color: rgba(15, 23, 42, 0.85) !important;
        }

        [data-testid="stSelectbox"] svg {
            fill: var(--text-secondary) !important;
            color: var(--text-secondary) !important;
        }

        [data-baseweb="popover"],
        [data-baseweb="menu"],
        ul[role="listbox"] {
            background-color: #0f172a !important;
            color: #f8fafc !important;
            border: 1px solid rgba(148, 163, 184, 0.25) !important;
            border-radius: 16px !important;
        }

        ul[role="listbox"] li,
        [role="option"] {
            color: #f8fafc !important;
            background-color: transparent !important;
        }

        [role="option"]:hover,
        [aria-selected="true"][role="option"] {
            background-color: rgba(99, 102, 241, 0.28) !important;
            color: #ffffff !important;
        }

        .stApp {
            background-color: var(--bg-base);
            background-image:
                radial-gradient(ellipse 80% 60% at 15% 10%, rgba(99, 102, 241, 0.24), transparent 60%),
                radial-gradient(ellipse 70% 55% at 85% 20%, rgba(6, 182, 212, 0.18), transparent 58%),
                radial-gradient(ellipse 75% 65% at 50% 90%, rgba(139, 92, 246, 0.18), transparent 62%),
                linear-gradient(160deg var(--in-oklab), #070b14 0%, #0d1426 50%, #090e1c 100%);
            background-attachment: fixed;
            overflow-x: hidden;
        }

        #MainMenu, footer {
            visibility: hidden;
        }

        header[data-testid="stHeader"] {
            background: transparent;
        }

        [data-testid="stMainBlockContainer"],
        [data-testid="stAppViewBlockContainer"],
        .block-container {
            position: relative;
            z-index: 2;
            max-width: 860px !important;
            width: 100% !important;
            margin-left: auto !important;
            margin-right: auto !important;
            padding: 3.25rem 1.5rem 4rem 1.5rem !important;
        }

        [data-testid="stVerticalBlock"] {
            width: 100% !important;
        }

        [data-testid="stHeaderActionElements"] {
            display: none !important;
        }

        /* Floating ambient background bubbles */
        .ambient-bubbles {
            position: fixed;
            inset: 0;
            overflow: hidden;
            pointer-events: none;
            z-index: 0;
        }

        .ambient-bubble {
            position: absolute;
            border-radius: 9999px;
            filter: blur(52px);
            opacity: 0.42;
            will-change: transform;
        }

        .ambient-bubble.b1 {
            width: 340px;
            height: 340px;
            top: -80px;
            left: -70px;
            background: radial-gradient(circle, rgba(99, 102, 241, 0.55), transparent 70%);
        }

        .ambient-bubble.b2 {
            width: 280px;
            height: 280px;
            top: 22%;
            right: -60px;
            background: radial-gradient(circle, rgba(6, 182, 212, 0.45), transparent 70%);
        }

        .ambient-bubble.b3 {
            width: 360px;
            height: 360px;
            bottom: -110px;
            left: 28%;
            background: radial-gradient(circle, rgba(139, 92, 246, 0.42), transparent 70%);
        }

        /* Hero bubble header */
        .hero-bubble {
            position: relative;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 2rem 2.25rem;
            margin-bottom: 1.35rem;
            border-radius: 26px;
            background: linear-gradient(135deg var(--in-oklab), rgba(22, 33, 58, 0.78), rgba(15, 23, 42, 0.62));
            border: 1px solid var(--border-subtle);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            box-shadow:
                0 20px 50px rgba(2, 6, 23, 0.55),
                inset 0 1px 0 rgba(255, 255, 255, 0.08);
            text-align: center !important;
        }

        .hero-pill {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            padding: 0.38rem 0.95rem;
            margin-bottom: 1rem;
            border-radius: 9999px;
            font-size: 0.76rem;
            font-weight: 600;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: #c7d2fe;
            background: rgba(99, 102, 241, 0.16);
            border: 1px solid rgba(129, 140, 248, 0.38);
        }

        .hero-dot {
            width: 8px;
            height: 8px;
            border-radius: 9999px;
            background: #22d3ee;
            box-shadow: 0 0 10px rgba(34, 211, 238, 0.85);
        }

        .hero-title {
            width: 100%;
            margin: 0 0 0.6rem 0;
            font-size: clamp(1.95rem, 4vw, 2.65rem);
            font-weight: 800;
            letter-spacing: -0.03em;
            line-height: 1.15;
            text-align: center !important;
            background: linear-gradient(95deg var(--in-oklab), #f8fafc 15%, #a5b4fc 55%, #67e8f9 95%);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }

        .hero-subtitle {
            width: 100%;
            max-width: 680px;
            margin: 0 auto !important;
            font-size: 0.98rem;
            line-height: 1.6;
            text-align: center !important;
            color: var(--text-secondary);
        }

        /* File uploader bubble styling */
        [data-testid="stFileUploader"] {
            padding: 1.15rem 1.35rem 1.3rem 1.35rem;
            margin-bottom: 1rem;
            border-radius: 24px;
            background: var(--bg-bubble);
            border: 1px solid var(--border-subtle);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            box-shadow:
                0 14px 36px rgba(2, 6, 23, 0.42),
                inset 0 1px 0 rgba(255, 255, 255, 0.06);
            transition: border-color 0.22s ease, background-color 0.22s ease;
        }

        [data-testid="stFileUploader"]:hover {
            border-color: var(--border-glow);
            background: var(--bg-bubble-hover);
        }

        [data-testid="stFileUploader"] label {
            font-weight: 600 !important;
            font-size: 0.92rem !important;
            color: var(--text-primary) !important;
            margin-bottom: 0.5rem !important;
        }

        [data-testid="stFileUploader"] small,
        [data-testid="stFileUploader"] span {
            color: var(--text-secondary) !important;
        }

        [data-testid="stFileUploaderDropzone"] {
            border-radius: 18px !important;
            border: 1.5px dashed rgba(129, 140, 248, 0.42) !important;
            background: rgba(11, 17, 32, 0.58) !important;
            padding: 1.35rem !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            text-align: center !important;
            gap: 1rem !important;
        }

        [data-testid="stFileUploaderDropzone"] button {
            border-radius: 9999px !important;
            padding: 0.5rem 1.25rem !important;
            background: linear-gradient(120deg var(--in-oklab), rgba(99, 102, 241, 0.35), rgba(6, 182, 212, 0.25)) !important;
            color: #eef2ff !important;
            border: 1px solid rgba(129, 140, 248, 0.5) !important;
            font-weight: 600 !important;
        }

        /* Primary & secondary pill buttons + Form submit button */
        div.stButton > button,
        div.stDownloadButton > button,
        [data-testid="stFormSubmitButton"] > button {
            width: 100%;
            border-radius: 9999px !important;
            padding: 0.72rem 1.35rem !important;
            font-size: 0.92rem !important;
            font-weight: 700 !important;
            letter-spacing: 0.01em;
            color: #ffffff !important;
            background: linear-gradient(120deg var(--in-oklab), #6366f1 0%, #4f46e5 45%, #06b6d4 100%) !important;
            border: 1px solid rgba(255, 255, 255, 0.18) !important;
            box-shadow:
                0 10px 26px rgba(79, 70, 229, 0.34),
                inset 0 1px 0 rgba(255, 255, 255, 0.2);
            transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.2s ease, filter 0.2s ease;
        }

        div.stDownloadButton > button,
        div.stButton > button[kind="secondary"] {
            background: rgba(24, 36, 63, 0.82) !important;
            border: 1px solid rgba(148, 163, 184, 0.3) !important;
            box-shadow: 0 8px 20px rgba(2, 6, 23, 0.3) !important;
        }

        div.stButton > button:hover,
        div.stDownloadButton > button:hover,
        [data-testid="stFormSubmitButton"] > button:hover {
            transform: translateY(-2px);
            box-shadow:
                0 14px 32px rgba(6, 182, 212, 0.28),
                0 6px 18px rgba(99, 102, 241, 0.32) !important;
            filter: brightness(1.07);
        }

        div.stButton > button:active,
        div.stDownloadButton > button:active,
        [data-testid="stFormSubmitButton"] > button:active {
            transform: translateY(0) scale(0.99);
        }

        /* Smooth glass quiz form & radio pills */
        [data-testid="stForm"] {
            border-radius: 26px !important;
            background: linear-gradient(155deg var(--in-oklab), rgba(22, 33, 58, 0.74), rgba(13, 20, 38, 0.84)) !important;
            border: 1px solid var(--border-subtle) !important;
            backdrop-filter: blur(10px);
            padding: 1.35rem 1.45rem !important;
            box-shadow: 0 16px 38px rgba(2, 6, 23, 0.42) !important;
        }

        .quiz-q-card {
            padding: 1rem 1.2rem;
            margin: 0.7rem 0 0.5rem 0;
            border-radius: 18px;
            background: rgba(15, 23, 42, 0.72);
            border: 1px solid rgba(148, 163, 184, 0.2);
            border-left: 3px solid var(--accent-1);
        }

        .quiz-banner {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 0.65rem;
            padding: 0.75rem 1.1rem;
            margin-bottom: 0.85rem;
            border-radius: 16px;
            background: rgba(99, 102, 241, 0.14);
            border: 1px solid rgba(129, 140, 248, 0.34);
            font-size: 0.84rem;
            font-weight: 600;
            color: #e0e7ff;
        }

        .quiz-q-meta {
            display: inline-block;
            padding: 0.2rem 0.65rem;
            margin-bottom: 0.4rem;
            border-radius: 9999px;
            font-size: 0.74rem;
            font-weight: 700;
            color: #c7d2fe;
            background: rgba(99, 102, 241, 0.22);
            border: 1px solid rgba(129, 140, 248, 0.36);
        }

        .quiz-q-text {
            font-size: 0.95rem;
            font-weight: 600;
            line-height: 1.55;
            color: var(--text-primary);
        }

        [data-testid="stRadio"] > div {
            gap: 0.5rem !important;
            margin-bottom: 0.75rem !important;
        }

        [data-testid="stRadio"] label {
            padding: 0.45rem 0.95rem !important;
            border-radius: 9999px !important;
            background: rgba(15, 23, 42, 0.72) !important;
            border: 1px solid rgba(148, 163, 184, 0.22) !important;
            transition: border-color 0.16s ease, background-color 0.16s ease !important;
        }

        [data-testid="stRadio"] label:hover {
            border-color: rgba(6, 182, 212, 0.55) !important;
            background: rgba(30, 41, 59, 0.85) !important;
        }

        /* Tabs styled as sleek pills (remove Streamlit red underline & border) */
        [data-testid="stTabs"] [data-baseweb="tab-list"],
        .stTabs [data-baseweb="tab-list"],
        div[data-baseweb="tab-list"] {
            display: flex !important;
            width: 100% !important;
            gap: 0.45rem !important;
            padding: 0.42rem !important;
            border-radius: 9999px !important;
            background: rgba(15, 23, 42, 0.8) !important;
            border: 1px solid var(--border-subtle) !important;
            backdrop-filter: blur(14px);
            margin-bottom: 1.15rem !important;
        }

        [data-testid="stTabs"] [data-baseweb="tab-highlight"],
        [data-testid="stTabs"] [data-baseweb="tab-border"],
        div[data-baseweb="tab-highlight"],
        div[data-baseweb="tab-border"] {
            display: none !important;
            opacity: 0 !important;
            height: 0 !important;
            background: transparent !important;
        }

        [data-testid="stTabs"] button[role="tab"],
        button[data-baseweb="tab"] {
            flex: 1 1 0 !important;
            justify-content: center !important;
            border-radius: 9999px !important;
            padding: 0.58rem 0.9rem !important;
            font-weight: 600 !important;
            color: var(--text-secondary) !important;
            background: transparent !important;
            border: 1px solid transparent !important;
            transition: background-color 0.2s ease, color 0.2s ease, border-color 0.2s ease !important;
        }

        [data-testid="stTabs"] button[role="tab"]:hover,
        button[data-baseweb="tab"]:hover {
            color: #ffffff !important;
            background: rgba(99, 102, 241, 0.14) !important;
        }

        [data-testid="stTabs"] button[role="tab"][aria-selected="true"],
        button[data-baseweb="tab"][aria-selected="true"] {
            background: linear-gradient(120deg var(--in-oklab), rgba(99, 102, 241, 0.48), rgba(6, 182, 212, 0.34)) !important;
            border: 1px solid rgba(129, 140, 248, 0.52) !important;
            color: #ffffff !important;
            box-shadow: 0 6px 18px rgba(79, 70, 229, 0.28) !important;
        }

        button[data-baseweb="tab"] p {
            color: inherit !important;
            margin: 0 !important;
        }

        /* Sleek glass expander */
        [data-testid="stExpander"] {
            border-radius: 22px !important;
            background: rgba(20, 30, 54, 0.64) !important;
            border: 1px solid var(--border-subtle) !important;
            backdrop-filter: blur(14px);
            box-shadow: 0 10px 28px rgba(2, 6, 23, 0.32) !important;
            overflow: hidden !important;
            margin-bottom: 0.75rem !important;
        }

        [data-testid="stExpander"] details {
            border: none !important;
            background: transparent !important;
        }

        [data-testid="stExpander"] summary {
            background: rgba(15, 23, 42, 0.5) !important;
            color: var(--text-primary) !important;
            padding: 0.75rem 1.15rem !important;
            font-weight: 600 !important;
        }

        [data-testid="stExpander"] summary:hover {
            background: rgba(99, 102, 241, 0.14) !important;
        }

        /* Weak-topic & quiz-history bubble cards */
        .tracker-card {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 0.75rem;
            padding: 0.95rem 1.25rem;
            margin-bottom: 0.7rem;
            border-radius: 20px;
            background: linear-gradient(145deg var(--in-oklab), rgba(24, 36, 63, 0.76), rgba(13, 20, 38, 0.84));
            border: 1px solid var(--border-subtle);
            backdrop-filter: blur(14px);
            box-shadow: 0 10px 26px rgba(2, 6, 23, 0.32);
        }

        .tracker-title {
            font-weight: 700;
            font-size: 0.94rem;
            color: var(--text-primary);
        }

        .tracker-sub {
            font-size: 0.8rem;
            color: var(--text-muted);
            margin-top: 0.15rem;
        }

        .tracker-pill-warn {
            padding: 0.3rem 0.85rem;
            border-radius: 9999px;
            font-size: 0.78rem;
            font-weight: 700;
            color: #fde68a;
            background: rgba(245, 158, 11, 0.18);
            border: 1px solid rgba(251, 191, 36, 0.4);
        }

        .tracker-pill-score {
            padding: 0.3rem 0.85rem;
            border-radius: 9999px;
            font-size: 0.78rem;
            font-weight: 700;
            color: #c7d2fe;
            background: rgba(99, 102, 241, 0.22);
            border: 1px solid rgba(129, 140, 248, 0.42);
        }

        /* Interactive Flashcard Grid & Flip Cards */
        .flashcard-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
            gap: 1rem;
            margin-top: 0.85rem;
        }

        .flashcard {
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            padding: 1.25rem 1.35rem;
            border-radius: 24px;
            background: linear-gradient(155deg var(--in-oklab), rgba(26, 39, 68, 0.84), rgba(14, 22, 42, 0.9));
            border: 1px solid rgba(129, 140, 248, 0.28);
            box-shadow:
                0 16px 36px rgba(2, 6, 23, 0.44),
                inset 0 1px 0 rgba(255, 255, 255, 0.08);
            transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.22s ease, box-shadow 0.22s ease;
        }

        .flashcard:hover {
            transform: translateY(-3px);
            border-color: rgba(34, 211, 238, 0.5);
            box-shadow:
                0 22px 44px rgba(2, 6, 23, 0.55),
                0 0 0 1px rgba(99, 102, 241, 0.22);
        }

        .flashcard-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.5rem;
            margin-bottom: 0.85rem;
        }

        .flashcard-num {
            padding: 0.26rem 0.78rem;
            border-radius: 9999px;
            font-size: 0.76rem;
            font-weight: 700;
            color: #e0e7ff;
            background: linear-gradient(120deg var(--in-oklab), rgba(99, 102, 241, 0.42), rgba(6, 182, 212, 0.3));
            border: 1px solid rgba(129, 140, 248, 0.45);
        }

        .flashcard-cite {
            padding: 0.24rem 0.7rem;
            border-radius: 9999px;
            font-size: 0.73rem;
            font-weight: 600;
            color: var(--text-secondary);
            background: rgba(15, 23, 42, 0.72);
            border: 1px solid rgba(148, 163, 184, 0.22);
        }

        .flashcard-front {
            font-size: 1rem;
            font-weight: 700;
            line-height: 1.5;
            color: #f8fafc;
            margin-bottom: 1rem;
        }

        .flashcard-flip {
            border-radius: 16px;
            background: rgba(15, 23, 42, 0.65);
            border: 1px solid rgba(148, 163, 184, 0.2);
            overflow: hidden;
        }

        .flashcard-flip summary {
            list-style: none;
            cursor: pointer;
            padding: 0.58rem 0.95rem;
            font-size: 0.84rem;
            font-weight: 700;
            color: #67e8f9;
            text-align: center;
            background: rgba(6, 182, 212, 0.12);
            transition: background-color 0.18s ease;
        }

        .flashcard-flip summary::-webkit-details-marker {
            display: none;
        }

        .flashcard-flip summary:hover {
            background: rgba(6, 182, 212, 0.22);
        }

        .flashcard-back {
            padding: 0.85rem 1rem;
            font-size: 0.9rem;
            line-height: 1.6;
            color: #d1fae5;
            background: rgba(16, 185, 129, 0.1);
            border-top: 1px solid rgba(52, 211, 153, 0.28);
        }

        /* Status & metadata bubble pills */
        .status-bubble {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 0.75rem;
            padding: 0.9rem 1.25rem;
            margin: 0.75rem 0 1rem 0;
            border-radius: 22px;
            background: var(--success-bg);
            border: 1px solid var(--success-border);
            backdrop-filter: blur(12px);
            color: var(--success-text);
            font-size: 0.92rem;
            font-weight: 600;
        }

        .meta-pills {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }

        .meta-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            padding: 0.32rem 0.82rem;
            border-radius: 9999px;
            font-size: 0.8rem;
            font-weight: 600;
            color: var(--text-primary);
            background: rgba(15, 23, 42, 0.74);
            border: 1px solid rgba(148, 163, 184, 0.28);
        }

        /* Clean single-pill inputs, number inputs, selectboxes & chat input */
        [data-testid="stTextInputRootElement"],
        [data-testid="stTextInput"] div[data-baseweb="input"],
        [data-testid="stTextInput"] div[data-baseweb="base-input"],
        [data-testid="stNumberInput"] div[data-baseweb="input"],
        [data-testid="stNumberInput"] div[data-baseweb="base-input"],
        [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
            border-radius: 9999px !important;
            background: rgba(15, 23, 42, 0.82) !important;
            border: 1px solid var(--border-subtle) !important;
            box-shadow: 0 8px 24px rgba(2, 6, 23, 0.3) !important;
            overflow: hidden !important;
        }

        [data-testid="stTextInput"] div[data-baseweb="base-input"],
        [data-testid="stNumberInput"] div[data-baseweb="base-input"] {
            border: none !important;
            box-shadow: none !important;
            background: transparent !important;
        }

        [data-testid="stTextInputRootElement"]:focus-within,
        [data-testid="stTextInput"] div[data-baseweb="input"]:focus-within,
        [data-testid="stNumberInput"] div[data-baseweb="input"]:focus-within {
            border-color: var(--accent-2) !important;
            box-shadow: 0 0 0 2px rgba(6, 182, 212, 0.28), 0 8px 24px rgba(2, 6, 23, 0.38) !important;
        }

        [data-testid="stTextInput"] input,
        [data-testid="stNumberInput"] input {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            color: var(--text-primary) !important;
            padding: 0.7rem 1.25rem !important;
            font-size: 0.94rem !important;
        }

        [data-testid="stNumberInput"] button {
            background: transparent !important;
            border: none !important;
            color: var(--text-secondary) !important;
        }

        [data-testid="stNumberInput"] button:hover {
            color: #ffffff !important;
            background: rgba(99, 102, 241, 0.22) !important;
        }

        [data-testid="stTextInput"] input::placeholder {
            color: var(--text-muted) !important;
        }

        [data-testid="stTextInput"] label,
        [data-testid="stNumberInput"] label,
        [data-testid="stSelectbox"] label {
            color: var(--text-secondary) !important;
            font-weight: 600 !important;
            font-size: 0.85rem !important;
            margin-bottom: 0.35rem !important;
        }

        /* Sleek glass pill chat input */
        [data-testid="stChatInput"] {
            border-radius: 9999px !important;
            background: rgba(15, 23, 42, 0.84) !important;
            border: 1px solid var(--border-subtle) !important;
            backdrop-filter: blur(14px);
            box-shadow: 0 12px 30px rgba(2, 6, 23, 0.42) !important;
            padding: 0.25rem 0.4rem !important;
        }

        [data-testid="stChatInput"]:focus-within {
            border-color: var(--accent-2) !important;
            box-shadow: 0 0 0 2px rgba(6, 182, 212, 0.25), 0 12px 30px rgba(2, 6, 23, 0.48) !important;
        }

        [data-testid="stChatInput"] > div,
        [data-testid="stChatInput"] textarea,
        [data-testid="stChatInput"] input {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            color: var(--text-primary) !important;
            caret-color: #22d3ee !important;
        }

        [data-testid="stChatInput"] textarea::placeholder,
        [data-testid="stChatInput"] input::placeholder {
            color: var(--text-muted) !important;
            opacity: 1 !important;
        }

        [data-testid="stChatInput"] button[data-testid="stChatInputSubmitButton"] {
            border-radius: 9999px !important;
            background: linear-gradient(120deg var(--in-oklab), #6366f1, #06b6d4) !important;
            color: #ffffff !important;
            border: none !important;
        }

        /* Page jump pills */
        .page-jump-bar {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.45rem;
            margin: 0.65rem 0 0.9rem 0;
            padding: 0.65rem 0.9rem;
            border-radius: 20px;
            background: rgba(15, 23, 42, 0.56);
            border: 1px solid rgba(148, 163, 184, 0.16);
        }

        .page-jump-label {
            font-size: 0.78rem;
            font-weight: 700;
            color: var(--text-muted);
            margin-right: 0.25rem;
        }

        .page-jump-pill {
            display: inline-block;
            padding: 0.24rem 0.65rem;
            border-radius: 9999px;
            font-size: 0.76rem;
            font-weight: 700;
            color: #c7d2fe !important;
            text-decoration: none !important;
            background: rgba(99, 102, 241, 0.18);
            border: 1px solid rgba(129, 140, 248, 0.32);
            transition: background-color 0.18s ease, transform 0.18s ease;
        }

        .page-jump-pill:hover {
            background: rgba(6, 182, 212, 0.28);
            transform: translateY(-1px);
        }

        .results-summary {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin: 0.5rem 0.25rem 0.25rem 0.25rem;
            font-size: 0.84rem;
            font-weight: 600;
            color: var(--text-muted);
        }

        /* Unified seamless page bubble card & AI result bubble */
        .page-bubble,
        .ai-bubble {
            margin-top: 1.15rem;
            border-radius: 26px;
            background: linear-gradient(155deg var(--in-oklab), rgba(24, 36, 63, 0.78), rgba(13, 20, 38, 0.86));
            border: 1px solid var(--border-subtle);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            box-shadow:
                0 16px 40px rgba(2, 6, 23, 0.45),
                inset 0 1px 0 rgba(255, 255, 255, 0.08);
            overflow: hidden;
            transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.24s ease, box-shadow 0.24s ease;
        }

        .page-bubble:hover {
            transform: translateY(-3px);
            border-color: var(--border-glow);
            box-shadow:
                0 22px 48px rgba(2, 6, 23, 0.58),
                0 0 0 1px rgba(99, 102, 241, 0.22),
                inset 0 1px 0 rgba(255, 255, 255, 0.12);
        }

        .page-bubble-top {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 0.75rem;
            padding: 0.95rem 1.35rem;
            background: rgba(15, 23, 42, 0.42);
            border-bottom: 1px solid rgba(148, 163, 184, 0.14);
        }

        .page-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.35rem 0.95rem;
            border-radius: 9999px;
            font-size: 0.84rem;
            font-weight: 700;
            color: #e0e7ff;
            background: linear-gradient(120deg var(--in-oklab), rgba(99, 102, 241, 0.36), rgba(6, 182, 212, 0.26));
            border: 1px solid rgba(129, 140, 248, 0.42);
        }

        .page-stats {
            display: inline-flex;
            flex-wrap: wrap;
            gap: 0.45rem;
            font-size: 0.78rem;
            font-weight: 600;
            color: var(--text-secondary);
        }

        .page-stat-chip {
            padding: 0.28rem 0.75rem;
            border-radius: 9999px;
            background: rgba(15, 23, 42, 0.72);
            border: 1px solid rgba(148, 163, 184, 0.22);
        }

        .page-bubble-body {
            padding: 1.2rem 1.4rem 1.35rem 1.4rem;
            max-height: 290px;
            overflow-y: auto;
            font-size: 0.94rem;
            line-height: 1.7;
            color: #e2e8f0;
            white-space: pre-wrap;
            word-break: break-word;
            scrollbar-width: thin;
            scrollbar-color: rgba(129, 140, 248, 0.45) transparent;
        }

        .page-bubble-body::-webkit-scrollbar {
            width: 7px;
        }

        .page-bubble-body::-webkit-scrollbar-track {
            background: transparent;
        }

        .page-bubble-body::-webkit-scrollbar-thumb {
            background: rgba(129, 140, 248, 0.38);
            border-radius: 9999px;
        }

        .page-empty {
            color: var(--text-muted);
            font-style: italic;
        }

        mark.search-hit {
            background: rgba(34, 211, 238, 0.26);
            color: #ecfeff;
            padding: 0.05rem 0.28rem;
            border-radius: 6px;
            border: 1px solid rgba(34, 211, 238, 0.45);
        }

        /* Chat bubbles */
        [data-testid="stChatMessage"] {
            border-radius: 22px !important;
            background: rgba(20, 30, 54, 0.7) !important;
            border: 1px solid var(--border-subtle) !important;
            padding: 0.85rem 1.15rem !important;
            margin-bottom: 0.75rem !important;
            backdrop-filter: blur(14px);
        }

        @media (prefers-reduced-motion: no-preference) {
            @keyframes floatBubbleOne {
                0%, 100% { transform: translate3d(0, 0, 0) scale(1); }
                50% { transform: translate3d(28px, 24px, 0) scale(1.06); }
            }

            @keyframes floatBubbleTwo {
                0%, 100% { transform: translate3d(0, 0, 0) scale(1); }
                50% { transform: translate3d(-26px, 30px, 0) scale(0.95); }
            }

            @keyframes floatBubbleThree {
                0%, 100% { transform: translate3d(0, 0, 0) scale(1); }
                50% { transform: translate3d(20px, -24px, 0) scale(1.05); }
            }

            @keyframes bubbleEnter {
                from {
                    opacity: 0;
                    transform: translate3d(0, 14px, 0) scale(0.985);
                }
                to {
                    opacity: 1;
                    transform: translate3d(0, 0, 0) scale(1);
                }
            }

            @keyframes pulseDot {
                0%, 100% { transform: scale(1); opacity: 0.95; }
                50% { transform: scale(1.25); opacity: 0.65; }
            }

            .ambient-bubble.b1 {
                animation: floatBubbleOne 16s ease-in-out infinite;
            }

            .ambient-bubble.b2 {
                animation: floatBubbleTwo 19s ease-in-out infinite;
            }

            .ambient-bubble.b3 {
                animation: floatBubbleThree 22s ease-in-out infinite;
            }

            .hero-dot {
                animation: pulseDot 2.8s ease-in-out infinite;
            }

            .hero-bubble,
            .status-bubble,
            .page-bubble,
            .ai-bubble {
                animation: bubbleEnter 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
            }
        }

        @media (forced-colors: active) {
            .hero-bubble,
            .status-bubble,
            .page-bubble,
            .ai-bubble,
            [data-testid="stFileUploader"] {
                border: 1px solid CanvasText;
            }
            .hero-title {
                background: none;
                color: CanvasText;
            }
        }
        </style>
        <div class="ambient-bubbles" aria-hidden="true">
            <div class="ambient-bubble b1"></div>
            <div class="ambient-bubble b2"></div>
            <div class="ambient-bubble b3"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
