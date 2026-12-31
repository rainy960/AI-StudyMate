from functools import lru_cache
import streamlit as st


@lru_cache(maxsize=1)
def _get_styles_html() -> str:
    return """
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Nunito:wght@600;700;800&display=swap" rel="stylesheet">
        <style>
        :root {
            color-scheme: light;
            --bg: #F8F6FF;
            --surface: #FFFFFF;
            --lavender: #E9E3FF;
            --lavender-dark: #D9D0FF;
            --purple: #6D3FE0;
            --navy: #1B1650;
            --muted: #6B6790;
            --cream: #FFF4E0;
            --yellow: #FFC61A;
            --orange: #FF9F1C;
            --green: #7ED87A;
            --green-soft: #E3F7E0;
            --correct-bg: #E3F7E0;
            --correct-border: #7ED87A;
            --correct-text: #1B5E20;
            --wrong-bg: #FFE8EC;
            --wrong-border: #FF8DA1;
            --wrong-text: #881337;
            --shadow: 0 6px 20px rgba(109, 63, 224, 0.10);
            --radius-card: 22px;
            --radius-pill: 999px;
            --ease: 200ms cubic-bezier(0.22, 1, 0.36, 1);
        }

        html, body, [class*="css"] {
            font-family: 'Nunito', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
            color: var(--navy);
            -webkit-font-smoothing: antialiased;
            scroll-behavior: smooth;
        }

        .stApp {
            background-color: var(--bg);
            color: var(--navy);
        }

        #MainMenu, footer, [data-testid="stAppDeployButton"], [data-testid="stHeaderActionElements"] {
            visibility: hidden;
            display: none !important;
        }

        header[data-testid="stHeader"] {
            background: transparent !important;
            height: 0.65rem !important;
            min-height: 0.65rem !important;
        }

        [data-testid="stMainBlockContainer"],
        [data-testid="stAppViewBlockContainer"],
        .block-container {
            max-width: min(880px, 95%) !important;
            width: 100% !important;
            margin-left: auto !important;
            margin-right: auto !important;
            padding: 0.35rem clamp(0.75rem, 2vw, 1.5rem) 1.5rem clamp(0.75rem, 2vw, 1.5rem) !important;
        }

        /* ==================== SIDEBAR (Responsive, inset, cream-to-lavender) ==================== */
        [data-testid="stSidebar"] {
            min-width: 224px !important;
            max-width: 270px !important;
            width: clamp(224px, 18.5vw, 270px) !important;
            margin: 10px 0 10px 10px !important;
            height: calc(100vh - 20px) !important;
            border-radius: var(--radius-card) !important;
            background: linear-gradient(180deg, #FFF4E0 0%, #FFFBF2 26%, #F4F0FF 68%, #E9E3FF 100%) !important;
            border: 1px solid var(--lavender) !important;
            box-shadow: var(--shadow) !important;
            overflow-y: auto !important;
            overflow-x: hidden !important;
        }

        [data-testid="stSidebar"] > div:first-child {
            background: transparent !important;
            height: 100% !important;
            display: flex !important;
            flex-direction: column !important;
        }

        [data-testid="stSidebarHeader"] {
            height: 1.6rem !important;
            min-height: 1.6rem !important;
            padding: 0.35rem 0.5rem 0 0.5rem !important;
        }

        [data-testid="stSidebarCollapseButton"],
        [data-testid="collapsedControl"],
        [data-testid="stSidebarHeader"] button {
            display: none !important;
            visibility: hidden !important;
        }

        [data-testid="stSidebarContent"],
        [data-testid="stSidebarUserContent"] {
            padding: 0 0.75rem 0.4rem 0.75rem !important;
        }

        .sm-wordmark {
            display: flex;
            flex-direction: column;
            align-items: center;
            text-align: center;
            gap: 0.2rem;
            margin: -0.9rem 0 0.5rem 0;
        }

        .sm-wordmark-cat {
            width: clamp(58px, 7.5vh, 80px) !important;
            height: auto !important;
            animation: smFloat 4s ease-in-out infinite;
        }

        .sm-wordmark-text {
            font-size: 1.15rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: var(--navy);
            line-height: 1.1;
        }

        .sm-wordmark-ai {
            color: var(--purple);
        }

        /* Dashed lavender upload box */
        [data-testid="stFileUploader"] {
            margin-bottom: 0.55rem;
        }

        [data-testid="stFileUploaderDropzone"] {
            background: rgba(255, 255, 255, 0.76) !important;
            border: 2px dashed var(--lavender-dark) !important;
            border-radius: 18px !important;
            padding: 0.85rem 0.55rem !important;
            transition: border-color var(--ease), transform var(--ease) !important;
        }

        [data-testid="stFileUploaderDropzone"]:hover {
            border-color: var(--purple) !important;
            transform: translateY(-2px);
        }

        [data-testid="stFileUploaderDropzone"] button {
            border-radius: var(--radius-pill) !important;
            background: var(--lavender) !important;
            color: var(--purple) !important;
            border: 1px solid var(--lavender-dark) !important;
            font-weight: 700 !important;
            font-size: 0.76rem !important;
        }

        /* Sidebar Extract Text button: yellow without PDF (secondary), purple with PDF (primary) */
        [data-testid="stSidebar"] .stButton > button {
            border-radius: var(--radius-pill) !important;
            font-weight: 800 !important;
            font-size: 0.82rem !important;
            padding: 0.5rem 0.9rem !important;
            border: none !important;
            box-shadow: 0 4px 12px rgba(109, 63, 224, 0.16) !important;
            transition: transform var(--ease), box-shadow var(--ease), filter var(--ease) !important;
        }

        [data-testid="stSidebar"] .stButton > button[kind="secondary"] {
            background: var(--yellow) !important;
            color: var(--navy) !important;
            box-shadow: 0 4px 12px rgba(255, 198, 26, 0.35) !important;
        }

        [data-testid="stSidebar"] .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #7C4DFF 0%, #6D3FE0 100%) !important;
            color: #FFFFFF !important;
        }

        [data-testid="stSidebar"] .stButton > button:hover {
            transform: translateY(-2px);
            filter: brightness(1.03);
        }

        /* Lavender file card in sidebar */
        .sm-file-card {
            background: var(--lavender);
            border: 1px solid var(--lavender-dark);
            border-radius: 16px;
            padding: 0.55rem 0.72rem;
            margin: 0.45rem 0 0.55rem 0;
        }

        .sm-file-top {
            display: flex;
            align-items: center;
            gap: 0.42rem;
        }

        .sm-file-dot {
            width: 8px;
            height: 8px;
            border-radius: 999px;
            background: var(--orange);
            flex-shrink: 0;
        }

        .sm-file-name {
            font-size: 0.74rem;
            font-weight: 800;
            color: var(--navy);
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .sm-file-meta {
            font-size: 0.68rem;
            font-weight: 600;
            color: var(--muted);
            margin-top: 0.14rem;
            padding-left: 0.78rem;
        }

        /* Sidebar expander */
        [data-testid="stSidebar"] [data-testid="stExpander"] {
            background: rgba(255, 255, 255, 0.88) !important;
            border: 1px solid var(--lavender-dark) !important;
            border-radius: 16px !important;
            margin: 0.45rem 0 !important;
        }

        [data-testid="stSidebar"] [data-testid="stExpander"] summary {
            font-size: 0.76rem !important;
            font-weight: 700 !important;
            color: var(--navy) !important;
            padding: 0.42rem 0.65rem !important;
            white-space: nowrap !important;
        }

        /* Purple toggle */
        [data-testid="stToggle"] label p {
            font-size: 0.78rem !important;
            font-weight: 700 !important;
            color: var(--navy) !important;
        }

        /* Sidebar bottom promo / mascot */
        .sm-sidebar-bottom {
            margin-top: 0.5rem;
            text-align: center;
            position: relative;
        }

        .sm-sidebar-bottom .sm-cat-img {
            width: clamp(72px, 10vh, 102px) !important;
            height: auto !important;
        }

        .sm-sidebar-tagline {
            font-size: 0.73rem;
            font-weight: 800;
            color: var(--navy);
            margin-top: 0.25rem;
        }

        .sm-study-smart-card {
            background: var(--cream);
            border: 1px solid #F3DFC1;
            border-radius: 18px;
            padding: 0.62rem 0.7rem;
            display: flex;
            align-items: center;
            gap: 0.52rem;
            text-align: left;
            box-shadow: 0 4px 12px rgba(255, 159, 28, 0.12);
        }

        .sm-study-smart-title {
            font-size: 0.76rem;
            font-weight: 800;
            color: var(--navy);
            line-height: 1.25;
        }

        .sm-sidebar-wave {
            margin: 0.55rem -0.75rem -1rem -0.75rem;
            line-height: 0;
            pointer-events: none;
        }

        /* ==================== HEADER PILL CARD ==================== */
        .sm-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.75rem;
            padding: 0.5rem 0.95rem;
            margin-bottom: 0.95rem;
            background: var(--surface);
            border: 1px solid var(--lavender);
            border-radius: var(--radius-pill);
            box-shadow: var(--shadow);
            animation: smFadeIn 260ms var(--ease) both;
        }

        .sm-header-left {
            display: flex;
            align-items: center;
            gap: 0.55rem;
            min-width: 0;
        }

        .sm-breadcrumb {
            display: flex;
            align-items: center;
            gap: 0.38rem;
            min-width: 0;
        }

        .sm-breadcrumb-label {
            font-size: 0.78rem;
            font-weight: 600;
            color: var(--muted);
            white-space: nowrap;
        }

        .sm-breadcrumb-sep {
            color: var(--orange);
            font-weight: 800;
        }

        .sm-breadcrumb-file {
            font-size: 0.85rem;
            font-weight: 800;
            color: var(--navy);
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            max-width: 340px;
        }

        .sm-status-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            border-radius: var(--radius-pill);
            padding: 0.25rem 0.75rem;
            font-size: 0.74rem;
            font-weight: 800;
            white-space: nowrap;
            flex-shrink: 0;
        }

        .sm-status-pill.ready {
            background: var(--green-soft);
            color: #216E26;
            border: 1px solid #BCEBB9;
        }

        .sm-status-pill.waiting {
            background: var(--cream);
            color: #9A5B00;
            border: 1px solid #FFE0A6;
        }

        .sm-status-dot {
            width: 7px;
            height: 7px;
            border-radius: 999px;
            background: currentColor;
        }

        /* ==================== WELCOME SCREEN CARD ==================== */
        .sm-welcome-card {
            position: relative;
            background: linear-gradient(180deg, #FFF4E0 0%, #FFF9F3 42%, #F0EBFF 100%);
            border: 1px solid var(--lavender);
            border-radius: var(--radius-card);
            box-shadow: var(--shadow);
            padding: clamp(1rem, 2.6vh, 1.85rem) clamp(1rem, 3vw, 1.8rem) 0 clamp(1rem, 3vw, 1.8rem);
            text-align: center;
            overflow: hidden;
            animation: smFadeIn 320ms var(--ease) both;
        }

        .sm-welcome-hero {
            position: relative;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            margin-bottom: 0.4rem;
        }

        .sm-welcome-burst {
            position: absolute;
            left: -40px;
            top: 22px;
            pointer-events: none;
        }

        .sm-welcome-cat {
            width: clamp(140px, 21vh, 198px) !important;
            height: auto !important;
            animation: smFloat 4.2s ease-in-out infinite;
        }

        .sm-welcome-title {
            font-size: clamp(1.22rem, 2.4vw, 1.5rem);
            font-weight: 800;
            color: var(--navy);
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            margin-bottom: 0.4rem;
        }

        .sm-welcome-desc {
            font-size: clamp(0.84rem, 1.4vw, 0.92rem);
            font-weight: 600;
            color: var(--navy);
            opacity: 0.85;
            line-height: 1.55;
            max-width: 480px;
            margin: 0 auto clamp(0.75rem, 1.8vh, 1.25rem) auto;
        }

        .sm-welcome-waves-wrap {
            position: relative;
            margin: 0 calc(-1 * clamp(1rem, 3vw, 1.8rem));
            padding: clamp(0.9rem, 2vh, 1.4rem) 1.5rem clamp(0.85rem, 1.8vh, 1.3rem) 1.5rem;
        }

        .sm-welcome-waves-bg {
            position: absolute;
            inset: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: 0;
        }

        .sm-welcome-icons {
            position: relative;
            z-index: 1;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: clamp(1.5rem, 4.5vw, 3.2rem);
        }

        /* ==================== TAB BANNER (140px) ==================== */
        .sm-tab-banner {
            position: relative;
            min-height: 132px;
            background: linear-gradient(115deg, #FFF4E0 0%, #F7F3FF 45%, #E9E3FF 100%);
            border: 1px solid var(--lavender-dark);
            border-radius: var(--radius-card);
            box-shadow: var(--shadow);
            padding: 0.95rem 1.4rem;
            margin: 0.55rem 0 0.95rem 0;
            display: flex;
            align-items: center;
            gap: 1.15rem;
            overflow: hidden;
            animation: smFadeIn 280ms var(--ease) both;
        }

        .sm-tab-banner-wave {
            position: absolute;
            right: 0;
            bottom: 0;
            height: 100%;
            pointer-events: none;
            z-index: 0;
        }

        .sm-tab-banner-faded-icon {
            position: absolute;
            right: 22px;
            top: 22px;
            opacity: 0.35;
            pointer-events: none;
            z-index: 0;
        }

        .sm-tab-banner-content {
            position: relative;
            z-index: 1;
        }

        .sm-tab-banner-title {
            font-size: 1.45rem;
            font-weight: 800;
            color: var(--navy);
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            line-height: 1.15;
        }

        .sm-tab-banner-sub {
            font-size: 0.84rem;
            font-weight: 600;
            color: var(--muted);
            margin-top: 0.25rem;
        }

        /* ==================== CARDS & KPIs ==================== */
        [data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {
            background: var(--surface) !important;
            border: 1px solid var(--lavender) !important;
            border-radius: var(--radius-card) !important;
            box-shadow: var(--shadow) !important;
            padding: 0.85rem 1.05rem !important;
        }

        .sm-card {
            background: var(--surface);
            border: 1px solid var(--lavender);
            border-radius: var(--radius-card);
            padding: 1rem 1.15rem;
            margin-bottom: 0.9rem;
            box-shadow: var(--shadow);
            animation: smFadeIn 280ms var(--ease) both;
            transition: transform var(--ease), box-shadow var(--ease);
        }

        .sm-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 26px rgba(109, 63, 224, 0.14);
        }

        .sm-kpi-card {
            background: var(--surface);
            border: 1px solid var(--lavender);
            border-radius: var(--radius-card);
            padding: 0.95rem 1.05rem;
            box-shadow: var(--shadow);
            transition: transform var(--ease);
            height: 100%;
        }

        .sm-kpi-card:hover {
            transform: translateY(-2px);
        }

        .sm-kpi-top {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            margin-bottom: 0.35rem;
        }

        .metric-label {
            font-size: 0.78rem;
            font-weight: 700;
            color: var(--navy);
        }

        .metric-value {
            font-size: 1.55rem;
            font-weight: 800;
            color: var(--navy);
            line-height: 1.15;
            margin-bottom: 0.25rem;
        }

        .metric-sub {
            display: flex;
            align-items: center;
            gap: 0.32rem;
            font-size: 0.72rem;
            font-weight: 600;
            color: var(--muted);
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        /* ==================== SCORE HISTORY TUBES ==================== */
        .sm-section-head {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            font-size: 0.96rem;
            font-weight: 800;
            color: var(--navy);
            margin-bottom: 0.3rem;
        }

        .score-chart {
            display: flex;
            align-items: flex-end;
            justify-content: space-around;
            gap: 1rem;
            height: 168px;
            padding: 0.65rem 0.5rem 0.2rem 0.5rem;
        }

        .score-bar-col {
            flex: 1;
            max-width: 72px;
            display: flex;
            flex-direction: column;
            align-items: center;
            height: 100%;
            justify-content: flex-end;
            gap: 0.35rem;
        }

        .score-bar-val {
            font-size: 0.8rem;
            font-weight: 800;
            color: var(--navy);
        }

        .score-bar-track {
            width: 34px;
            flex: 1;
            background: #EDEAF7;
            border-radius: 999px;
            display: flex;
            align-items: flex-end;
            overflow: hidden;
        }

        .score-bar-fill {
            width: 100%;
            background: linear-gradient(180deg, #A2ECA0 0%, #58C856 100%);
            border-radius: 999px;
            animation: smTubeFill 650ms var(--ease) both;
        }

        @keyframes smTubeFill {
            from { transform: scaleY(0); transform-origin: bottom; }
            to { transform: scaleY(1); transform-origin: bottom; }
        }

        .score-bar-lbl {
            font-size: 0.74rem;
            font-weight: 700;
            color: var(--muted);
        }

        /* Focus topics & Recent attempts */
        .weak-row {
            margin-bottom: 0.65rem;
        }

        .weak-head {
            display: flex;
            justify-content: space-between;
            font-size: 0.8rem;
            font-weight: 700;
            color: var(--navy);
            margin-bottom: 0.25rem;
        }

        .weak-pct {
            color: var(--purple);
        }

        .weak-bar-track {
            width: 100%;
            height: 9px;
            background: #EDEAF7;
            border-radius: 999px;
            overflow: hidden;
        }

        .weak-bar-fill {
            height: 100%;
            background: linear-gradient(90deg, var(--orange) 0%, var(--yellow) 100%);
            border-radius: 999px;
        }

        .attempt-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.65rem;
            padding: 0.52rem 0;
            border-bottom: 1px dashed var(--lavender-dark);
        }

        .attempt-row:last-child {
            border-bottom: none;
        }

        .attempt-title {
            font-size: 0.78rem;
            font-weight: 800;
            color: var(--navy);
            word-break: break-word;
        }

        .attempt-meta {
            font-size: 0.7rem;
            font-weight: 600;
            color: var(--muted);
        }

        .attempt-score-pill {
            background: var(--green-soft);
            border: 1px solid #BCEBB9;
            border-radius: 999px;
            padding: 0.2rem 0.62rem;
            font-size: 0.72rem;
            font-weight: 800;
            color: #216E26;
            white-space: nowrap;
        }

        /* ==================== BUTTONS, INPUTS, READER, CHAT, QUIZ ==================== */
        [data-testid="stMain"] .stButton > button,
        [data-testid="stMain"] .stDownloadButton > button,
        [data-testid="stMain"] [data-testid="stPopover"] > button,
        [data-testid="stMain"] [data-testid="stFormSubmitButton"] > button {
            border-radius: var(--radius-pill) !important;
            font-weight: 800 !important;
            font-size: 0.82rem !important;
            border: 1px solid var(--lavender-dark) !important;
            background: var(--surface) !important;
            color: var(--navy) !important;
            box-shadow: 0 3px 10px rgba(109, 63, 224, 0.08) !important;
            transition: transform var(--ease), background-color var(--ease) !important;
        }

        [data-testid="stMain"] .stButton > button[kind="primary"],
        [data-testid="stMain"] [data-testid="stFormSubmitButton"] > button {
            background: linear-gradient(135deg, #7C4DFF 0%, #6D3FE0 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
        }

        [data-testid="stMain"] .stButton > button:hover,
        [data-testid="stMain"] [data-testid="stFormSubmitButton"] > button:hover {
            transform: translateY(-2px);
        }

        [data-testid="InputInstructions"] {
            display: none !important;
        }

        [data-testid="stTextInputRootElement"],
        [data-testid="stTextInput"] div[data-baseweb="input"],
        [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
            border-radius: var(--radius-pill) !important;
            background: var(--surface) !important;
            border: 1px solid var(--lavender-dark) !important;
            box-shadow: 0 2px 8px rgba(109, 63, 224, 0.06) !important;
        }

        [data-testid="stTextInput"] div[data-baseweb="base-input"] {
            border: none !important;
            background: transparent !important;
        }

        [data-testid="stTextInput"] input {
            background: transparent !important;
            color: var(--navy) !important;
            font-size: 0.84rem !important;
            font-weight: 600 !important;
        }

        /* Reader page pills & cards */
        .page-jump-bar {
            display: flex;
            flex-wrap: wrap;
            gap: 0.4rem;
            margin: 0.5rem 0 0.85rem 0;
        }

        .page-jump-pill {
            display: inline-block;
            padding: 0.28rem 0.78rem;
            border-radius: var(--radius-pill);
            background: var(--surface);
            border: 1px solid var(--lavender-dark);
            color: var(--navy) !important;
            text-decoration: none !important;
            font-size: 0.75rem;
            font-weight: 700;
            transition: transform var(--ease), background-color var(--ease);
        }

        .page-jump-pill:hover,
        .page-jump-pill.active {
            background: var(--lavender);
            color: var(--purple) !important;
            transform: translateY(-1px);
        }

        .page-card-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.75rem;
            margin-bottom: 0.5rem;
            padding-bottom: 0.42rem;
            border-bottom: 1px dashed var(--lavender-dark);
        }

        .page-card-title {
            font-size: 0.92rem;
            font-weight: 800;
            color: var(--navy);
        }

        .page-card-meta {
            background: var(--lavender);
            border-radius: var(--radius-pill);
            padding: 0.14rem 0.58rem;
            font-size: 0.72rem;
            font-weight: 800;
            color: var(--purple);
            flex-shrink: 0;
        }

        .page-card-body {
            font-size: 0.88rem;
            line-height: 1.62;
            color: var(--navy);
            white-space: pre-wrap;
            word-break: break-word;
        }

        .search-hit {
            background: var(--yellow);
            color: var(--navy);
            border-radius: 5px;
            padding: 0 3px;
            font-weight: 800;
        }

        /* Chat bubbles */
        .chat-empty-state {
            text-align: center;
            padding: 2rem 1rem;
            color: var(--muted);
            font-size: 0.86rem;
            font-weight: 700;
        }

        .chat-row-user {
            display: flex;
            justify-content: flex-end;
            margin: 0.5rem 0;
        }

        .chat-bubble-user {
            background: linear-gradient(135deg, #7C4DFF 0%, #6D3FE0 100%);
            color: #FFFFFF;
            border-radius: 20px 20px 6px 20px;
            padding: 0.65rem 1rem;
            max-width: 78%;
            font-size: 0.86rem;
            font-weight: 600;
            line-height: 1.5;
            box-shadow: 0 4px 12px rgba(109, 63, 224, 0.22);
        }

        .chat-row-assistant {
            display: flex;
            justify-content: flex-start;
            margin: 0.5rem 0;
        }

        .chat-bubble-assistant {
            background: var(--surface);
            color: var(--navy);
            border: 1px solid var(--lavender-dark);
            border-radius: 20px 20px 20px 6px;
            padding: 0.72rem 1rem;
            max-width: 82%;
            font-size: 0.86rem;
            font-weight: 600;
            line-height: 1.55;
            box-shadow: var(--shadow);
        }

        /* Summary segmented radio & Flashcards */
        [data-testid="stMain"] [data-testid="stRadio"]:not([data-testid="stForm"] [data-testid="stRadio"]) div[role="radiogroup"] {
            display: inline-flex !important;
            flex-wrap: wrap !important;
            gap: 4px !important;
            padding: 4px !important;
            background: var(--surface) !important;
            border: 1px solid var(--lavender) !important;
            border-radius: var(--radius-pill) !important;
            box-shadow: var(--shadow) !important;
        }

        [data-testid="stMain"] [data-testid="stRadio"]:not([data-testid="stForm"] [data-testid="stRadio"]) label > div:not(:has([data-testid="stMarkdownContainer"])),
        [data-testid="stMain"] [data-testid="stRadio"]:not([data-testid="stForm"] [data-testid="stRadio"]) input[type="radio"],
        [data-testid="stMain"] [data-testid="stRadio"]:not([data-testid="stForm"] [data-testid="stRadio"]) svg {
            display: none !important;
            width: 0 !important;
            height: 0 !important;
        }

        [data-testid="stMain"] [data-testid="stRadio"]:not([data-testid="stForm"] [data-testid="stRadio"]) label {
            padding: 6px 14px !important;
            border-radius: var(--radius-pill) !important;
            font-size: 0.82rem !important;
            font-weight: 700 !important;
            color: var(--muted) !important;
            margin: 0 !important;
        }

        [data-testid="stMain"] [data-testid="stRadio"]:not([data-testid="stForm"] [data-testid="stRadio"]) label:has(input:checked) {
            background: var(--lavender) !important;
            color: var(--purple) !important;
        }

        [data-testid="stMain"] [data-testid="stRadio"]:not([data-testid="stForm"] [data-testid="stRadio"]) label:has(input:checked) p {
            color: var(--purple) !important;
        }

        .flashcard-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
            gap: 0.85rem;
            margin-top: 0.45rem;
        }

        .flashcard {
            background: var(--surface);
            border: 1px solid var(--lavender);
            border-radius: var(--radius-card);
            padding: 0.95rem 1.05rem;
            box-shadow: var(--shadow);
        }

        .flashcard-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.4rem;
        }

        .flashcard-label {
            font-size: 0.68rem;
            font-weight: 800;
            text-transform: uppercase;
            color: var(--purple);
        }

        .flashcard-tag {
            background: var(--lavender);
            border-radius: var(--radius-pill);
            padding: 0.14rem 0.55rem;
            font-size: 0.68rem;
            font-weight: 700;
            color: var(--purple);
        }

        .flashcard-front {
            font-size: 0.9rem;
            font-weight: 700;
            color: var(--navy);
            line-height: 1.45;
        }

        .flashcard-flip summary {
            cursor: pointer;
            font-size: 0.76rem;
            font-weight: 800;
            color: var(--purple);
            margin-top: 0.45rem;
        }

        .flashcard-back {
            margin-top: 0.45rem;
            padding-top: 0.45rem;
            border-top: 1px dashed var(--lavender-dark);
            font-size: 0.82rem;
            color: var(--navy);
        }

        /* Quiz */
        .quiz-q-card {
            background: var(--surface);
            border: 1px solid var(--lavender);
            border-radius: var(--radius-card);
            padding: 0.9rem 1.1rem;
            margin: 0.7rem 0 0.4rem 0;
            box-shadow: var(--shadow);
        }

        .quiz-q-meta {
            font-size: 0.74rem;
            font-weight: 800;
            color: var(--purple);
            margin-bottom: 0.24rem;
        }

        .quiz-q-text {
            font-size: 0.95rem;
            font-weight: 800;
            color: var(--navy);
        }

        .quiz-result-correct {
            background: var(--correct-bg);
            border: 1px solid var(--correct-border);
            color: var(--correct-text);
            border-radius: 18px;
            padding: 0.8rem 1rem;
            margin-bottom: 0.55rem;
            font-size: 0.84rem;
        }

        .quiz-result-wrong {
            background: var(--wrong-bg);
            border: 1px solid var(--wrong-border);
            color: var(--wrong-text);
            border-radius: 18px;
            padding: 0.8rem 1rem;
            margin-bottom: 0.55rem;
            font-size: 0.84rem;
        }

        @keyframes smFadeIn {
            from { opacity: 0; transform: translateY(6px); }
            to { opacity: 1; transform: translateY(0); }
        }

        @keyframes smFloat {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-4px); }
        }

        /* Responsive device auto-adjust */
        @media (max-width: 768px) {
            header[data-testid="stHeader"] {
                height: 2.6rem !important;
                min-height: 2.6rem !important;
            }
            [data-testid="stSidebarCollapseButton"],
            [data-testid="collapsedControl"],
            [data-testid="stSidebarHeader"] button {
                display: inline-flex !important;
                visibility: visible !important;
            }
            [data-testid="stSidebar"] {
                margin: 0 !important;
                height: 100vh !important;
                border-radius: 0 22px 22px 0 !important;
            }
            .sm-header {
                flex-wrap: wrap;
                border-radius: 20px;
                padding: 0.5rem 0.75rem;
            }
            .sm-breadcrumb-file {
                max-width: 180px;
            }
            .sm-tab-banner {
                padding: 0.75rem 0.9rem;
                gap: 0.75rem;
            }
            .sm-tab-banner .sm-cat-img {
                width: 76px !important;
            }
            .sm-tab-banner-title {
                font-size: 1.15rem;
            }
        }

        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                animation-duration: 0.01ms !important;
                animation-iteration-count: 1 !important;
                transition-duration: 0.01ms !important;
            }
        }
        </style>
        """


def inject_custom_styles() -> None:
    """Inject the lavender-cream AI StudyMate design system matching design/reference.png."""
    st.html(_get_styles_html())
