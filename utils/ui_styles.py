"""
Cricbuzz LiveStats — Shared UI Design System
Central CSS + reusable component library for all pages.
"""

# ── Master Design Token System ────────────────────────────────────────────────
GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,300;0,400;0,500;0,600;0,700;0,800;1,400&display=swap');

/* ── Reset & Base ── */
html, body, [class*="css"]  { font-family: 'Inter', sans-serif !important; }
section[data-testid="stSidebar"] { background: #0a0d14 !important; border-right: 1px solid rgba(247,151,30,0.15); }
.main .block-container         { padding: 1.5rem 2rem 3rem 2rem !important; max-width: 1400px; }
h1,h2,h3,h4,h5,h6             { font-family: 'Inter', sans-serif !important; }

/* ── Streamlit element overrides ── */
div[data-testid="stMetric"]          { background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); border-radius: 12px; padding: 1rem 1.2rem; }
div[data-testid="stMetricLabel"]     { font-size: 0.8rem !important; color: rgba(255,255,255,0.55) !important; text-transform: uppercase; letter-spacing: 0.05em; }
div[data-testid="stMetricValue"]     { font-size: 1.6rem !important; font-weight: 700 !important; color: #ffffff !important; }
div[data-testid="stMetricDelta"]     { font-size: 0.8rem !important; }
div[data-testid="stTab"] button      { font-family: 'Inter', sans-serif !important; font-weight: 600; font-size: 0.9rem; }
div[data-testid="stDataFrame"]       { border-radius: 10px; overflow: hidden; border: 1px solid rgba(255,255,255,0.07); }
button[data-testid="baseButton-primary"] {
    background: linear-gradient(135deg, #f7971e, #ffd200) !important;
    color: #000 !important; font-weight: 700 !important;
    border: none !important; border-radius: 8px !important;
    transition: transform 0.15s, box-shadow 0.15s !important;
}
button[data-testid="baseButton-primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 20px rgba(247,151,30,0.4) !important;
}

/* ── Sidebar styling ── */
section[data-testid="stSidebar"] .stMarkdown p { font-size: 0.85rem; color: rgba(255,255,255,0.7); }
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 { color: #f7971e !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar             { width: 6px; height: 6px; }
::-webkit-scrollbar-track       { background: transparent; }
::-webkit-scrollbar-thumb       { background: rgba(247,151,30,0.35); border-radius: 3px; }

/* ══════════════════════════════════════════════ */
/*  SHARED COMPONENT CLASSES                      */
/* ══════════════════════════════════════════════ */

/* Page header */
.page-header {
    background: linear-gradient(135deg, #0f2027 0%, #203a43 60%, #1a2a35 100%);
    border-radius: 14px;
    padding: 1.6rem 2rem;
    margin-bottom: 1.8rem;
    border: 1px solid rgba(247,151,30,0.2);
    display: flex;
    align-items: center;
    gap: 1rem;
}
.page-header-icon  { font-size: 2.4rem; line-height: 1; }
.page-header-title { font-size: 1.7rem; font-weight: 800; color: #fff; margin: 0; line-height: 1.2; }
.page-header-sub   { font-size: 0.85rem; color: rgba(255,255,255,0.55); margin-top: 0.2rem; }

/* Section label */
.section-label {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: rgba(255,255,255,0.4);
    margin-bottom: 0.6rem;
    padding-left: 0.1rem;
}

/* Divider */
.fancy-divider {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(247,151,30,0.35), transparent);
    margin: 1.6rem 0;
}

/* Card */
.card {
    background: linear-gradient(145deg, rgba(255,255,255,0.04), rgba(255,255,255,0.01));
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    padding: 1.3rem 1.5rem;
    transition: border-color 0.25s, transform 0.2s;
    height: 100%;
}
.card:hover { border-color: rgba(247,151,30,0.35); transform: translateY(-2px); }

/* KPI card */
.kpi-card {
    background: linear-gradient(145deg, #1a2236, #111827);
    border: 1px solid rgba(247,151,30,0.2);
    border-radius: 14px;
    padding: 1.2rem 1.5rem;
    text-align: center;
    position: relative;
    overflow: hidden;
    transition: border-color 0.25s, box-shadow 0.25s;
}
.kpi-card::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 3px;
    background: linear-gradient(90deg, #f7971e, #ffd200);
}
.kpi-card:hover {
    border-color: rgba(247,151,30,0.5);
    box-shadow: 0 8px 32px rgba(247,151,30,0.12);
}
.kpi-medal  { font-size: 1.6rem; margin-bottom: 0.3rem; }
.kpi-label  { font-size: 0.72rem; color: rgba(255,255,255,0.45); text-transform: uppercase; letter-spacing: 0.08em; }
.kpi-value  { font-size: 1.25rem; font-weight: 800; color: #fff; margin: 0.2rem 0; line-height: 1.25; }
.kpi-sub    { font-size: 0.82rem; color: #f7971e; font-weight: 600; }

/* Match card */
.match-card {
    background: linear-gradient(145deg, #141b2d, #0f1724);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 1rem;
    transition: border-color 0.25s;
    position: relative;
    overflow: hidden;
}
.match-card:hover { border-color: rgba(247,151,30,0.35); }
.match-meta {
    font-size: 0.74rem;
    color: rgba(255,255,255,0.4);
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 0.7rem;
}
.match-team-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 1rem;
    font-weight: 700;
    color: #fff;
    margin-bottom: 0.35rem;
}
.match-score {
    font-size: 0.95rem;
    font-weight: 700;
    color: #f7971e;
    font-variant-numeric: tabular-nums;
}
.status-live   { display:inline-block; background:rgba(211,47,47,0.18); color:#ff5252; border:1px solid rgba(211,47,47,0.4); border-radius:20px; padding:2px 10px; font-size:0.74rem; font-weight:700; }
.status-result { display:inline-block; background:rgba(25,118,210,0.15); color:#64b5f6; border:1px solid rgba(25,118,210,0.35); border-radius:20px; padding:2px 10px; font-size:0.74rem; font-weight:600; }

/* Series header */
.series-header {
    background: rgba(247,151,30,0.08);
    border-left: 3px solid #f7971e;
    border-radius: 0 8px 8px 0;
    padding: 0.5rem 1rem;
    font-size: 0.78rem;
    font-weight: 700;
    color: #f7971e;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    margin: 1.2rem 0 0.7rem 0;
}

/* Filter pill (radio buttons) */
div[data-testid="stRadio"] > div {
    display: flex !important;
    flex-wrap: wrap !important;
    gap: 0.4rem !important;
}
div[data-testid="stRadio"] label {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 20px !important;
    padding: 0.2rem 0.85rem !important;
    font-size: 0.8rem !important;
    cursor: pointer !important;
    transition: all 0.2s !important;
    font-weight: 500;
}
div[data-testid="stRadio"] label:hover {
    border-color: rgba(247,151,30,0.5) !important;
    background: rgba(247,151,30,0.1) !important;
}

/* SQL code display */
.sql-code-block {
    background: #0d1117;
    border: 1px solid rgba(247,151,30,0.25);
    border-radius: 10px;
    padding: 1rem 1.3rem;
    font-family: 'Courier New', 'Fira Code', monospace;
    font-size: 0.8rem;
    color: #79c0ff;
    white-space: pre-wrap;
    overflow-x: auto;
    line-height: 1.6;
    margin: 0.5rem 0 1.2rem 0;
}
.sql-keyword  { color: #ff7b72; }

/* Tier badges */
.badge-beginner     { display:inline-block; background:#0d3321; color:#56d364; border:1px solid rgba(86,211,100,0.3); padding:3px 12px; border-radius:20px; font-size:0.75rem; font-weight:700; letter-spacing:0.04em; }
.badge-intermediate { display:inline-block; background:#0c2340; color:#58a6ff; border:1px solid rgba(88,166,255,0.3); padding:3px 12px; border-radius:20px; font-size:0.75rem; font-weight:700; letter-spacing:0.04em; }
.badge-advanced     { display:inline-block; background:#2d1417; color:#ff7b72; border:1px solid rgba(255,123,114,0.3); padding:3px 12px; border-radius:20px; font-size:0.75rem; font-weight:700; letter-spacing:0.04em; }

/* Form styling */
div[data-testid="stForm"] {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 1.2rem !important;
}

/* Alert styling */
div[data-testid="stAlert"] { border-radius: 10px !important; }

/* Input fields */
div[data-baseweb="input"] input,
div[data-baseweb="select"] div,
div[data-baseweb="textarea"] textarea {
    border-radius: 8px !important;
}

/* Spinner */
div[data-testid="stSpinner"] { text-align: center; padding: 2rem; }

/* Stat pill */
.stat-pill {
    display: inline-block;
    background: rgba(247,151,30,0.12);
    border: 1px solid rgba(247,151,30,0.3);
    border-radius: 20px;
    padding: 0.2rem 0.8rem;
    font-size: 0.76rem;
    color: #f7971e;
    font-weight: 600;
    margin: 0.15rem;
}

/* Live dot pulse animation */
@keyframes pulse {
    0%   { opacity: 1; transform: scale(1); }
    50%  { opacity: 0.4; transform: scale(0.85); }
    100% { opacity: 1; transform: scale(1); }
}
.live-dot {
    display: inline-block;
    width: 8px; height: 8px;
    background: #ff4444;
    border-radius: 50%;
    margin-right: 6px;
    animation: pulse 1.4s infinite;
    vertical-align: middle;
}

/* Danger zone */
.danger-zone {
    border: 1px solid rgba(220,53,69,0.3);
    border-radius: 12px;
    padding: 1.2rem;
    background: rgba(220,53,69,0.05);
}
</style>
"""

# ── Sidebar component ─────────────────────────────────────────────────────────
SIDEBAR_HTML = """
<div style='text-align:center; padding: 0.5rem 0 1rem 0;'>
    <div style='font-size:3rem; line-height:1;'>🏏</div>
    <div style='font-size:1.1rem; font-weight:800; color:#f7971e; margin-top:0.4rem; letter-spacing:0.02em;'>Cricbuzz LiveStats</div>
    <div style='font-size:0.73rem; color:rgba(255,255,255,0.4); margin-top:0.2rem;'>Real-Time Analytics Engine</div>
</div>
<hr style='border:none; height:1px; background:rgba(247,151,30,0.2); margin:0 0 1rem 0;'>
"""

SIDEBAR_FOOTER_HTML = """
<hr style='border:none; height:1px; background:rgba(255,255,255,0.06); margin:1rem 0 0.8rem 0;'>
<div style='font-size:0.7rem; color:rgba(255,255,255,0.25); text-align:center; line-height:1.6;'>
    Python · Streamlit · SQLite · Plotly<br>
    <span style='color:rgba(247,151,30,0.5);'>v2.0 Production</span>
</div>
"""

def inject_global_css():
    """Inject the shared design system CSS into any Streamlit page."""
    import streamlit as st
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)

def render_sidebar():
    """Render the branded sidebar header. Streamlit handles page nav automatically."""
    import streamlit as st
    with st.sidebar:
        st.markdown(SIDEBAR_HTML, unsafe_allow_html=True)
        st.markdown(SIDEBAR_FOOTER_HTML, unsafe_allow_html=True)

def page_header(icon: str, title: str, subtitle: str = ""):
    """Renders a premium page header banner."""
    import streamlit as st
    sub_html = f"<div class='page-header-sub'>{subtitle}</div>" if subtitle else ""
    st.markdown(f"""
    <div class='page-header'>
        <div class='page-header-icon'>{icon}</div>
        <div>
            <div class='page-header-title'>{title}</div>
            {sub_html}
        </div>
    </div>
    """, unsafe_allow_html=True)

def section_label(text: str):
    """Small uppercase section divider label."""
    import streamlit as st
    st.markdown(f"<div class='section-label'>{text}</div>", unsafe_allow_html=True)

def fancy_divider():
    import streamlit as st
    st.markdown("<div class='fancy-divider'></div>", unsafe_allow_html=True)

def kpi_card(medal: str, label: str, player_name: str, country: str, rating):
    """Render a premium KPI player card."""
    import streamlit as st
    st.markdown(f"""
    <div class='kpi-card'>
        <div class='kpi-medal'>{medal}</div>
        <div class='kpi-label'>{label}</div>
        <div class='kpi-value'>{player_name}</div>
        <div class='kpi-sub'>🌍 {country} &nbsp;·&nbsp; ⭐ {rating}</div>
    </div>
    """, unsafe_allow_html=True)
