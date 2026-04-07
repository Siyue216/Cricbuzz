"""
Cricbuzz LiveStats — Home Page  (UI v2)
"""
import streamlit as st
import pandas as pd
from utils.init_db import initialize_database, seed_database
from utils.db_connection import get_db_connection
from utils.ui_styles import inject_global_css, render_sidebar, page_header, fancy_divider, section_label

st.set_page_config(page_title="Cricbuzz LiveStats", page_icon="🏏", layout="wide", initial_sidebar_state="expanded")
inject_global_css()
render_sidebar()
initialize_database()
seed_database()

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='
    background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
    border-radius: 18px;
    padding: 3rem 2.5rem;
    text-align: center;
    margin-bottom: 2rem;
    border: 1px solid rgba(247,151,30,0.2);
    position: relative;
    overflow: hidden;
'>
    <div style='font-size:3.8rem; margin-bottom:0.5rem;'>🏏</div>
    <div style='font-size:2.8rem; font-weight:900;
                background:linear-gradient(90deg,#f7971e,#ffd200);
                -webkit-background-clip:text; -webkit-text-fill-color:transparent;
                letter-spacing:-0.02em; margin-bottom:0.5rem;'>
        Cricbuzz LiveStats
    </div>
    <div style='font-size:1.05rem; color:rgba(255,255,255,0.6); margin-bottom:1.5rem;'>
        Real-Time Cricket Intelligence &nbsp;·&nbsp; SQL Analytics &nbsp;·&nbsp; ICC Rankings
    </div>
    <div>
        <span class='stat-pill'>🔴 Live Scores</span>
        <span class='stat-pill'>📊 ICC Rankings</span>
        <span class='stat-pill'>🧮 25 SQL Queries</span>
        <span class='stat-pill'>⚡ Auto-Refresh 30s</span>
        <span class='stat-pill'>🗄️ SQLite Analytics</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── DB Stat Cards ─────────────────────────────────────────────────────────────
section_label("📈 DATABASE OVERVIEW")
try:
    conn   = get_db_connection()
    stats  = {
        ("👥", "Teams",        "Registered international sides"):  pd.read_sql("SELECT COUNT(*) as c FROM teams",        conn).iloc[0]['c'],
        ("🏏", "Players",      "Elite cricketers tracked"):         pd.read_sql("SELECT COUNT(*) as c FROM players",      conn).iloc[0]['c'],
        ("🏟️", "Matches",      "Historical match records"):         pd.read_sql("SELECT COUNT(*) as c FROM matches",      conn).iloc[0]['c'],
        ("📋", "Performances", "Individual innings records"):        pd.read_sql("SELECT COUNT(*) as c FROM performances", conn).iloc[0]['c'],
        ("🌍", "Venues",       "Cricket grounds catalogued"):        pd.read_sql("SELECT COUNT(*) as c FROM venues",       conn).iloc[0]['c'],
    }
    conn.close()
    cols = st.columns(5)
    for col, ((icon, label, desc), val) in zip(cols, stats.items()):
        with col:
            st.markdown(f"""
            <div class='card' style='text-align:center;'>
                <div style='font-size:1.8rem;'>{icon}</div>
                <div style='font-size:2rem; font-weight:800; color:#f7971e;'>{int(val)}</div>
                <div style='font-size:0.85rem; font-weight:600; color:#fff; margin:0.1rem 0;'>{label}</div>
                <div style='font-size:0.72rem; color:rgba(255,255,255,0.4);'>{desc}</div>
            </div>
            """, unsafe_allow_html=True)
except Exception as e:
    st.warning(f"Database unavailable: {e}")

fancy_divider()

# ── Feature Cards ─────────────────────────────────────────────────────────────
section_label("🧭 PLATFORM MODULES")
features = [
    ("🔴", "Live Match Feed",       "Real-time scorecard streaming with 30-second auto-refresh, format filters, and inline per-match scorecard expansion.",    "Live · Accurate · Fast"),
    ("📊", "ICC Global Rankings",   "Live worldwide player rankings across Batsmen, Bowlers & All-Rounders in Test, ODI & T20 formats with KPI leader cards.", "Ranking · Trending · Global"),
    ("🔍", "SQL Analytics Engine",  "Execute 25 deep-dive analytical queries — Beginner → Advanced — including Window Functions, CTEs, and PIVOT-style logic.", "Insight · Explore · Export"),
    ("⚙️", "Data Management",       "Full CRUD interface: add, update, and remove players, teams, and match records with form validation and cascade deletes.", "Create · Update · Delete"),
]
cols = st.columns(4)
for col, (icon, title, desc, tags) in zip(cols, features):
    with col:
        tag_pills = " ".join([f"<span class='stat-pill' style='font-size:0.68rem;'>{t}</span>" for t in tags.split(" · ")])
        st.markdown(f"""
        <div class='card'>
            <div style='font-size:2rem; margin-bottom:0.6rem;'>{icon}</div>
            <div style='font-size:0.95rem; font-weight:700; color:#f7971e; margin-bottom:0.5rem;'>{title}</div>
            <div style='font-size:0.82rem; color:rgba(255,255,255,0.6); line-height:1.55; margin-bottom:0.8rem;'>{desc}</div>
            <div>{tag_pills}</div>
        </div>
        """, unsafe_allow_html=True)

fancy_divider()

# ── Architecture ──────────────────────────────────────────────────────────────
section_label("🧱 SYSTEM ARCHITECTURE")
col_a, col_b = st.columns([1.1, 0.9])
with col_a:
    st.markdown("""
    **Tech Stack**

    | Layer | Technology |
    |---|---|
    | UI Framework | Streamlit |
    | Data Processing | Pandas |
    | Visualization | Plotly |
    | Database | SQLite 3 |
    | API Integration | REST + RapidAPI |
    | Caching | `@st.cache_data` TTL |
    | Auto-Refresh | streamlit-autorefresh |
    | Language | Python 3.11 |
    """)
with col_b:
    st.markdown("""
    **Project Structure**
    ```
    Cricbuzz/
    ├── Home.py
    ├── cricbuzz.db
    ├── pages/
    │   ├── 1_🔴_Live_Matches.py
    │   ├── 2_📊_Top_Stats.py
    │   ├── 3_🔍_SQL_Queries.py
    │   └── 4_⚙️_CRUD_Operations.py
    └── utils/
        ├── api_client.py
        ├── db_connection.py
        ├── init_db.py
        └── ui_styles.py     ← Design System
    ```
    """)

fancy_divider()
st.markdown("""
<div style='text-align:center; padding:1rem;'>
    <span style='font-size:0.8rem; color:rgba(255,255,255,0.3);'>
        Cricbuzz LiveStats &nbsp;·&nbsp; v2.0 &nbsp;·&nbsp; Built with Python & Streamlit
    </span>
</div>
""", unsafe_allow_html=True)
