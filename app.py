"""
TEYZIX CORE — Elite AI Document Intelligence
=============================================
Production-grade, principal-designer-level Streamlit app.
"""

import time
import streamlit as st
from pypdf import PdfReader

from summarizer import (
    preprocess_text,
    calculate_word_frequencies,
    score_and_rank_sentences,
    generate_summary,
    calculate_summary_length,
    get_keyword_analytics,
)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="TEYZIX CORE",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# DESIGN SYSTEM
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Tokens ── */
:root {
    --c-bg:          #060912;
    --c-surface:     #0D1117;
    --c-card:        #111827;
    --c-card-hi:     #151E2E;
    --c-border:      rgba(255,255,255,0.07);
    --c-border-hi:   rgba(255,255,255,0.14);
    --c-iris:        #6B7FFF;
    --c-iris-glow:   rgba(107,127,255,0.18);
    --c-mint:        #2FD9A6;
    --c-mint-glow:   rgba(47,217,166,0.14);
    --c-amber:       #F5A623;
    --c-red:         #FF5A5F;
    --c-text-1:      #F0F4FF;
    --c-text-2:      #8892A4;
    --c-text-3:      #3E4A5E;
    --radius-xl:     20px;
    --radius-lg:     14px;
    --radius-md:     9px;
    --radius-sm:     6px;
}

/* ── Reset & base ── */
*, *::before, *::after { box-sizing: border-box; }

html, body, .stApp {
    background: var(--c-bg) !important;
    font-family: 'Inter', system-ui, sans-serif;
    color: var(--c-text-1);
}

.block-container {
    max-width: 1280px !important;
    padding: 0 2rem 4rem !important;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, header[data-testid="stHeader"], footer { visibility: hidden; height: 0; }
[data-testid="stToolbar"] { display: none; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: var(--c-surface) !important;
    border-right: 1px solid var(--c-border) !important;
}
section[data-testid="stSidebar"] * { font-family: 'Inter', sans-serif; }
section[data-testid="stSidebar"] .sidebar-logo {
    display: flex; align-items: center; gap: 10px;
    padding: 24px 0 20px;
    border-bottom: 1px solid var(--c-border);
    margin-bottom: 24px;
}
section[data-testid="stSidebar"] .sidebar-logo .mark {
    width: 32px; height: 32px; border-radius: 9px;
    background: linear-gradient(135deg, var(--c-iris), var(--c-mint));
    display: flex; align-items: center; justify-content: center;
    font-size: 15px; font-weight: 700;
    font-family: 'Space Grotesk', sans-serif; color: #fff;
    letter-spacing: -0.5px; flex-shrink: 0;
}
section[data-testid="stSidebar"] .sidebar-logo .wordmark {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 15px; font-weight: 600; color: var(--c-text-1);
    letter-spacing: 0.04em;
}
section[data-testid="stSidebar"] .sidebar-logo .wordmark span { color: var(--c-iris); }
section[data-testid="stSidebar"] label {
    color: var(--c-text-2) !important;
    font-size: 12px !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 500 !important;
}
.sidebar-section-title {
    font-size: 10px; font-weight: 600; letter-spacing: 0.12em;
    text-transform: uppercase; color: var(--c-text-3);
    padding: 0 0 8px; border-bottom: 1px solid var(--c-border);
    margin: 20px 0 14px;
}
.sidebar-spec-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 6px 0; border-bottom: 1px solid var(--c-border);
}
.sidebar-spec-label { font-size: 12px; color: var(--c-text-2); }
.sidebar-spec-value {
    font-size: 11px; font-family: 'JetBrains Mono', monospace;
    color: var(--c-mint); background: rgba(47,217,166,0.08);
    padding: 2px 8px; border-radius: 4px;
    border: 1px solid rgba(47,217,166,0.18);
}

/* ── Slider override ── */
div[data-testid="stSlider"] > div > div > div > div {
    background: var(--c-iris) !important;
}
div[data-testid="stSlider"] [data-testid="stSliderThumb"] {
    background: var(--c-iris) !important;
    border-color: var(--c-iris) !important;
}

/* ── Nav eyebrow ── */
.top-bar {
    display: flex; align-items: center; justify-content: space-between;
    padding: 22px 0 18px;
    border-bottom: 1px solid var(--c-border);
    margin-bottom: 32px;
}
.top-bar-left { display: flex; align-items: center; gap: 14px; }
.top-bar-logo {
    width: 36px; height: 36px; border-radius: 10px;
    background: linear-gradient(135deg, var(--c-iris), var(--c-mint));
    display: flex; align-items: center; justify-content: center;
    font-family: 'Space Grotesk', sans-serif; font-size: 15px;
    font-weight: 700; color: #fff; letter-spacing: -0.5px;
}
.top-bar-wordmark {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 18px; font-weight: 600; letter-spacing: 0.04em; color: var(--c-text-1);
}
.top-bar-wordmark span { color: var(--c-iris); }
.top-bar-tag {
    font-size: 11px; font-weight: 500; letter-spacing: 0.06em;
    padding: 3px 10px; border-radius: 999px;
    background: rgba(107,127,255,0.10); color: var(--c-iris);
    border: 1px solid rgba(107,127,255,0.22);
}

/* ── Hero ── */
.hero { padding: 0 0 40px; }
.hero-eyebrow {
    font-size: 12px; font-weight: 500; letter-spacing: 0.14em;
    text-transform: uppercase; color: var(--c-mint);
    margin-bottom: 14px; display: flex; align-items: center; gap: 8px;
}
.hero-eyebrow::before {
    content: ''; display: inline-block; width: 20px; height: 1px;
    background: var(--c-mint);
}
.hero h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(2.4rem, 5vw, 3.4rem);
    font-weight: 700; letter-spacing: -0.03em; line-height: 1.1;
    color: var(--c-text-1); margin: 0 0 16px;
}
.hero h1 em {
    font-style: normal;
    background: linear-gradient(90deg, var(--c-iris) 0%, var(--c-mint) 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero p {
    font-size: 1.05rem; line-height: 1.7; color: var(--c-text-2);
    max-width: 520px; margin: 0;
}

/* ── Step labels ── */
.step-label {
    display: flex; align-items: center; gap: 10px;
    margin: 0 0 14px;
}
.step-num {
    width: 22px; height: 22px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 500;
    color: var(--c-iris); border: 1px solid rgba(107,127,255,0.35);
    background: rgba(107,127,255,0.08); flex-shrink: 0;
}
.step-title {
    font-size: 13px; font-weight: 500; color: var(--c-text-2);
    letter-spacing: 0.04em;
}

/* ── Input toggles ── */
div[data-testid="stRadio"] > div { gap: 8px !important; }
div[data-testid="stRadio"] label {
    background: var(--c-card); border: 1px solid var(--c-border) !important;
    border-radius: var(--radius-md) !important;
    padding: 9px 16px !important; font-size: 13px !important;
    color: var(--c-text-2) !important; font-weight: 500 !important;
    cursor: pointer; transition: all 0.15s;
}
div[data-testid="stRadio"] label:has(input:checked) {
    background: rgba(107,127,255,0.10) !important;
    border-color: var(--c-iris) !important;
    color: var(--c-iris) !important;
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    background: var(--c-card) !important;
    border: 1.5px dashed var(--c-border-hi) !important;
    border-radius: var(--radius-lg) !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: var(--c-iris) !important;
    background: rgba(107,127,255,0.04) !important;
}

/* ── Text area ── */
textarea {
    background: var(--c-card) !important;
    border: 1px solid var(--c-border-hi) !important;
    border-radius: var(--radius-lg) !important;
    color: var(--c-text-1) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 13px !important;
    padding: 16px !important;
    resize: vertical;
}
textarea:focus { border-color: var(--c-iris) !important; outline: none !important; box-shadow: 0 0 0 3px var(--c-iris-glow) !important; }

/* ── Divider ── */
hr { border: none; border-top: 1px solid var(--c-border); margin: 32px 0; }

/* ── Metric strip ── */
.metrics-strip {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px;
    margin: 0 0 32px;
}
.metric-tile {
    background: var(--c-card); border: 1px solid var(--c-border);
    border-radius: var(--radius-lg); padding: 20px;
    position: relative; overflow: hidden;
}
.metric-tile::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, var(--c-iris), var(--c-mint));
}
.metric-tile .m-label {
    font-size: 11px; font-weight: 500; letter-spacing: 0.1em;
    text-transform: uppercase; color: var(--c-text-3); margin-bottom: 8px;
}
.metric-tile .m-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2rem; font-weight: 700; color: var(--c-text-1); line-height: 1;
}
.metric-tile .m-value.iris { color: var(--c-iris); }
.metric-tile .m-value.mint { color: var(--c-mint); }
.metric-tile .m-sub {
    font-size: 12px; color: var(--c-text-3); margin-top: 4px;
}

/* ── Dual panel ── */
.panel-header {
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 16px;
}
.panel-label {
    font-size: 11px; font-weight: 600; letter-spacing: 0.1em;
    text-transform: uppercase; display: flex; align-items: center; gap: 8px;
}
.panel-label.iris { color: var(--c-iris); }
.panel-label.mint { color: var(--c-mint); }
.panel-label .dot {
    width: 6px; height: 6px; border-radius: 50%; background: currentColor;
}
.panel-tag {
    font-size: 11px; font-family: 'JetBrains Mono', monospace;
    color: var(--c-text-3); background: var(--c-surface);
    border: 1px solid var(--c-border); border-radius: var(--radius-sm);
    padding: 2px 8px;
}

.doc-panel {
    background: var(--c-card); border: 1px solid var(--c-border);
    border-radius: var(--radius-xl); padding: 24px;
    min-height: 440px; max-height: 500px; overflow-y: auto;
    font-size: 14px; line-height: 1.8; color: var(--c-text-2);
}
.doc-panel::-webkit-scrollbar { width: 4px; }
.doc-panel::-webkit-scrollbar-track { background: transparent; }
.doc-panel::-webkit-scrollbar-thumb { background: var(--c-border-hi); border-radius: 2px; }

.summary-panel {
    background: var(--c-card-hi);
    border: 1px solid rgba(107,127,255,0.22);
    border-radius: var(--radius-xl); padding: 24px;
    min-height: 440px; max-height: 500px; overflow-y: auto;
    font-size: 15px; line-height: 1.85; color: var(--c-text-1);
    position: relative;
}
.summary-panel::-webkit-scrollbar { width: 4px; }
.summary-panel::-webkit-scrollbar-track { background: transparent; }
.summary-panel::-webkit-scrollbar-thumb { background: rgba(107,127,255,0.3); border-radius: 2px; }
.summary-panel::before {
    content: ''; position: absolute;
    top: 0; left: 0; right: 0; bottom: 0;
    border-radius: var(--radius-xl);
    background: radial-gradient(ellipse at top left, rgba(107,127,255,0.05) 0%, transparent 70%);
    pointer-events: none;
}

/* ── Download button ── */
.stDownloadButton > button {
    background: linear-gradient(135deg, var(--c-iris), #8B7FF8) !important;
    color: #fff !important; border: none !important;
    border-radius: var(--radius-md) !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important; font-size: 13px !important;
    letter-spacing: 0.02em !important;
    padding: 10px 20px !important;
    transition: opacity 0.15s, transform 0.15s !important;
}
.stDownloadButton > button:hover { opacity: 0.85 !important; transform: translateY(-1px) !important; }

/* ── Keyword analytics ── */
.analytics-wrap {
    background: var(--c-card); border: 1px solid var(--c-border);
    border-radius: var(--radius-xl); overflow: hidden;
}
.analytics-head {
    display: flex; align-items: center; justify-content: space-between;
    padding: 20px 24px;
    border-bottom: 1px solid var(--c-border);
}
.analytics-head-title {
    font-size: 13px; font-weight: 600; letter-spacing: 0.06em;
    text-transform: uppercase; color: var(--c-text-2);
}
.analytics-head-badge {
    font-size: 11px; font-family: 'JetBrains Mono', monospace;
    color: var(--c-mint); background: rgba(47,217,166,0.08);
    border: 1px solid rgba(47,217,166,0.18);
    padding: 2px 10px; border-radius: 999px;
}
.kw-row {
    display: flex; align-items: center; gap: 16px;
    padding: 16px 24px; border-bottom: 1px solid var(--c-border);
    transition: background 0.12s;
}
.kw-row:last-child { border-bottom: none; }
.kw-row:hover { background: rgba(255,255,255,0.02); }
.kw-rank {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px; color: var(--c-text-3); min-width: 24px;
}
.kw-name {
    font-size: 14px; font-weight: 500; color: var(--c-text-1);
    min-width: 140px;
}
.kw-bar-track {
    flex: 1; height: 4px; border-radius: 2px;
    background: rgba(255,255,255,0.05); overflow: hidden;
}
.kw-bar-fill {
    height: 100%; border-radius: 2px;
    background: linear-gradient(90deg, var(--c-iris), var(--c-mint));
    transition: width 0.6s cubic-bezier(.16,1,.3,1);
}
.kw-hits {
    font-size: 12px; font-family: 'JetBrains Mono', monospace;
    color: var(--c-text-3); min-width: 56px; text-align: right;
}
.kw-density {
    font-size: 12px; font-family: 'JetBrains Mono', monospace;
    color: var(--c-mint); min-width: 56px; text-align: right;
    font-weight: 500;
}

/* ── Empty state ── */
.empty {
    text-align: center; padding: 80px 40px;
    border: 1.5px dashed var(--c-border);
    border-radius: var(--radius-xl); color: var(--c-text-3);
}
.empty-icon { font-size: 2rem; margin-bottom: 12px; }
.empty-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.1rem; font-weight: 600; color: var(--c-text-2);
    margin-bottom: 6px;
}
.empty-sub { font-size: 14px; color: var(--c-text-3); }

/* ── Spinner ── */
.stSpinner { color: var(--c-iris) !important; }

/* ── Alerts ── */
[data-testid="stAlert"] {
    background: rgba(255,90,95,0.08) !important;
    border: 1px solid rgba(255,90,95,0.2) !important;
    border-radius: var(--radius-md) !important;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <div class="mark">TX</div>
        <div class="wordmark">TEYZIX <span>CORE</span></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section-title">Extraction Settings</div>', unsafe_allow_html=True)

    summary_percentage = st.slider(
        "Summary ratio",
        min_value=10, max_value=50, value=25, step=5,
        format="%d%%",
        help="Percentage of source sentences to retain in the summary.",
    )

    st.markdown('<div class="sidebar-section-title">Engine Specs</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="sidebar-spec-row">
        <span class="sidebar-spec-label">NLP Core</span>
        <span class="sidebar-spec-value">spaCy</span>
    </div>
    <div class="sidebar-spec-row">
        <span class="sidebar-spec-label">Model</span>
        <span class="sidebar-spec-value">en_core_web_sm</span>
    </div>
    <div class="sidebar-spec-row">
        <span class="sidebar-spec-label">Method</span>
        <span class="sidebar-spec-value">Freq. Vector</span>
    </div>
    <div class="sidebar-spec-row">
        <span class="sidebar-spec-label">Version</span>
        <span class="sidebar-spec-value">v2.0</span>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# TOP BAR
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="top-bar">
    <div class="top-bar-left">
        <div class="top-bar-logo">TX</div>
        <div class="top-bar-wordmark">TEYZIX <span>CORE</span></div>
    </div>
    <div class="top-bar-tag">AI Document Intelligence</div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# HERO
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">Automated Document Summarization Tool</div>
    <h1>Text Summarizer &<br><em>Keyword Density Analyzer</em></h1>
    <p>Upload any report, contract, or article. TEYZIX CORE extracts the signal and discards the noise — giving you a precise, executive-ready brief in seconds.</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# INPUT
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="step-label">
    <div class="step-num">01</div>
    <div class="step-title">Provide your document</div>
</div>
""", unsafe_allow_html=True)

input_mode = st.radio(
    "Input method",
    ("Upload file  (.txt / .pdf)", "Paste text directly"),
    horizontal=True,
    label_visibility="collapsed",
)

raw_text = ""

if input_mode.startswith("Upload"):
    uploaded_file = st.file_uploader(
        "Drop file here",
        type=["txt", "pdf"],
        label_visibility="collapsed",
    )
    if uploaded_file is not None:
        try:
            fn = uploaded_file.name.lower()
            if fn.endswith(".txt"):
                raw_text = uploaded_file.read().decode("utf-8")
            elif fn.endswith(".pdf"):
                with st.spinner("Reading PDF…"):
                    reader = PdfReader(uploaded_file)
                    raw_text = "\n".join(
                        p.extract_text() for p in reader.pages if p.extract_text()
                    )
            if not raw_text.strip():
                st.warning("No readable text found in this file.")
        except Exception as e:
            st.error(f"Could not read file: {e}")
else:
    raw_text = st.text_area(
        "Paste text",
        height=180,
        placeholder="Paste an article, report, contract, or transcript…",
        label_visibility="collapsed",
    )

# ─────────────────────────────────────────────────────────────────────────────
# PROCESSING + OUTPUT
# ─────────────────────────────────────────────────────────────────────────────
if raw_text.strip():
    with st.spinner("Analysing…"):
        time.sleep(0.1)
        sentences, clean_tokens = preprocess_text(raw_text)

    if not sentences or not clean_tokens:
        st.error("Could not detect sentence boundaries. Try a longer or cleaner document.")
    else:
        total_sentences  = len(sentences)
        total_tokens     = len(clean_tokens)
        num_sentences    = calculate_summary_length(total_sentences, summary_percentage)
        word_frequencies = calculate_word_frequencies(clean_tokens)
        ranked_sentences = score_and_rank_sentences(sentences, word_frequencies)
        summary_output   = generate_summary(sentences, ranked_sentences, num_sentences)
        reduction_pct    = 100 - summary_percentage

        # ── Metrics ──────────────────────────────────────────────────────────
        st.markdown(f"""
        <div class="metrics-strip">
            <div class="metric-tile">
                <div class="m-label">Source sentences</div>
                <div class="m-value">{total_sentences}</div>
                <div class="m-sub">original document</div>
            </div>
            <div class="metric-tile">
                <div class="m-label">Summary sentences</div>
                <div class="m-value iris">{num_sentences}</div>
                <div class="m-sub">extracted output</div>
            </div>
            <div class="metric-tile">
                <div class="m-label">Reduction</div>
                <div class="m-value mint">{reduction_pct}%</div>
                <div class="m-sub">less to read</div>
            </div>
            <div class="metric-tile">
                <div class="m-label">Tokens analysed</div>
                <div class="m-value">{total_tokens:,}</div>
                <div class="m-sub">lexical units</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Dual panel ────────────────────────────────────────────────────────
        st.markdown("""
        <div class="step-label">
            <div class="step-num">02</div>
            <div class="step-title">Review document alongside summary</div>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2, gap="large")

        with col1:
            st.markdown(f"""
            <div class="panel-header">
                <div class="panel-label iris"><span class="dot"></span> Source document</div>
                <div class="panel-tag">{total_sentences} sentences</div>
            </div>
            <div class="doc-panel">
                {raw_text.replace(chr(10), '<br>')}
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="panel-header">
                <div class="panel-label mint"><span class="dot"></span> AI-extracted summary</div>
                <div class="panel-tag">{num_sentences} sentences · {summary_percentage}% ratio</div>
            </div>
            <div class="summary-panel">
                {summary_output}
            </div>
            """, unsafe_allow_html=True)

            st.write("")
            st.download_button(
                label="⬇  Export summary as .txt",
                data=summary_output,
                file_name="teyzix_summary.txt",
                mime="text/plain",
                use_container_width=True,
            )

        # ── Analytics ─────────────────────────────────────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div class="step-label">
            <div class="step-num">03</div>
            <div class="step-title">Keyword frequency analysis</div>
        </div>
        """, unsafe_allow_html=True)

        analytics = get_keyword_analytics(word_frequencies, total_tokens, top_n=5)

        if analytics:
            max_count = max(c for _, c, _ in analytics) or 1
            # Build the ENTIRE block as one string — never interpolate a
            # pre-built HTML string into a second f-string, Streamlit will
            # escape the inner tags on the second pass.
            parts = []
            parts.append('<div class="analytics-wrap">')
            parts.append(
                f'<div class="analytics-head">'
                f'<div class="analytics-head-title">Top keywords by density</div>'
                f'<div class="analytics-head-badge">Top {len(analytics)} terms</div>'
                f'</div>'
            )
            for i, (word, count, density) in enumerate(analytics, 1):
                fill = round(min(100.0, (count / max_count) * 100), 1)
                parts.append(
                    f'<div class="kw-row">'
                    f'<div class="kw-rank">0{i}</div>'
                    f'<div class="kw-name">{word}</div>'
                    f'<div class="kw-bar-track">'
                    f'<div class="kw-bar-fill" style="width:{fill}%"></div>'
                    f'</div>'
                    f'<div class="kw-hits">{count} hits</div>'
                    f'<div class="kw-density">{density:.2f}%</div>'
                    f'</div>'
                )
            parts.append('</div>')
            st.markdown("".join(parts), unsafe_allow_html=True)
        else:
            st.info("No significant keywords detected.")

else:
    st.markdown("""
    <div class="empty">
        <div class="empty-icon">◎</div>
        <div class="empty-title">Ready for input</div>
        <div class="empty-sub">Upload a file or paste text above to begin.</div>
    </div>
    """, unsafe_allow_html=True)
