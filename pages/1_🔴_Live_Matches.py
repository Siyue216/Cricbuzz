"""
Cricbuzz LiveStats — Live Matches  (UI v2)
All backend logic preserved. Purely presentational upgrade.
"""
import streamlit as st
import pandas as pd
import time
from streamlit_autorefresh import st_autorefresh
from utils.api_client import fetch_live_matches, fetch_match_scorecard, fetch_recent_matches, fetch_upcoming_matches
from utils.ui_styles import inject_global_css, render_sidebar, page_header, fancy_divider

st.set_page_config(page_title="Live Matches · Cricbuzz LiveStats", page_icon="🔴", layout="wide")
inject_global_css()
render_sidebar()

# ── Auto-refresh ──────────────────────────────────────────────────────────────
st_autorefresh(interval=30000, limit=None, key="live_score_autorefresh")

# ── Page Header ───────────────────────────────────────────────────────────────
page_header("🔴", "Live Cricket Scores",
            "Real-time scorecards · Auto-refreshes every 30 seconds")

# ── Refresh indicator ─────────────────────────────────────────────────────────
st.markdown("""
<div style='display:flex; align-items:center; gap:0.6rem; margin-bottom:1rem;'>
    <span class='live-dot'></span>
    <span style='font-size:0.78rem; color:rgba(255,255,255,0.4); font-weight:600; text-transform:uppercase; letter-spacing:0.06em;'>
        Live · Updates every 30 seconds
    </span>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# BACKEND LOGIC — UNCHANGED
# ══════════════════════════════════════════════════════════════════════════════

def format_score(s_dict):
    """Safely extracts and formats runs, wickets, and overs into a clean string."""
    if not s_dict: return ""
    runs = s_dict.get('runs')
    wkts = s_dict.get('wickets')
    ovs  = s_dict.get('overs')
    if runs is None or str(runs) == '': return ""
    if ovs is not None and str(ovs) != '':
        ovs_str = str(ovs)
        if ".6" in ovs_str:
            base_over = int(float(ovs_str))
            ovs = f"{base_over + 1}"
    base = f"{runs}-{wkts}" if wkts is not None and str(wkts) != '' else f"{runs}"
    return f"{base} ({ovs})" if ovs is not None and str(ovs) != '' else base

def toggle_scorecard_state(state_key):
    """Callback to securely flip boolean state persistence across reruns."""
    st.session_state[state_key] = not st.session_state.get(state_key, False)

# ══════════════════════════════════════════════════════════════════════════════
# UI LAYER — Redesigned
# ══════════════════════════════════════════════════════════════════════════════

def render_match(match_obj, is_live):
    """Renders a single match card with premium UI."""
    try:
        info  = match_obj.get('matchInfo', {})
        score = match_obj.get('matchScore', {})

        m_desc   = info.get('matchDesc', '')
        venue    = info.get('venueInfo', {}).get('city', '')
        ground   = info.get('venueInfo', {}).get('ground', '')
        t1_name  = info.get('team1', {}).get('teamName', 'Team 1')
        t2_name  = info.get('team2', {}).get('teamName', 'Team 2')
        s1_str   = format_score(score.get('team1Score', {}).get('inngs1', {}))
        s2_str   = format_score(score.get('team2Score', {}).get('inngs1', {}))
        status   = info.get('status', '')
        is_won   = "won" in status.lower()
        status_badge = f"<span class='status-result'>{status}</span>" if is_won else f"<span class='status-live'><span class='live-dot'></span>{status}</span>"

        st.markdown(f"""
        <div class='match-card'>
            <div class='match-meta'>📍 {m_desc} &nbsp;·&nbsp; {venue}{', ' + ground if ground else ''}</div>
            <div class='match-team-row'>
                <span>🏏 {t1_name}</span>
                <span class='match-score'>{s1_str}</span>
            </div>
            <div class='match-team-row'>
                <span>🏏 {t2_name}</span>
                <span class='match-score'>{s2_str}</span>
            </div>
            <div style='margin-top:0.6rem;'>{status_badge}</div>
        </div>
        """, unsafe_allow_html=True)

        # Scorecard state controller
        match_id  = info.get('matchId')
        state_key = f"show_{match_id}_{is_live}"
        if state_key not in st.session_state:
            st.session_state[state_key] = False

        btn_label = "▲ Hide Scorecard" if st.session_state[state_key] else "▼ Load Detailed Scorecard"
        st.button(btn_label, key=f"btn_{state_key}", on_click=toggle_scorecard_state, args=(state_key,))

        if st.session_state[state_key]:
            sc_cache_key = f"scorecard_data_{match_id}"
            if sc_cache_key not in st.session_state:
                with st.spinner("Fetching scorecard..."):
                    st.session_state[sc_cache_key] = fetch_match_scorecard(match_id)

            sc_data = st.session_state.get(sc_cache_key)
            if sc_data and 'scorecard' in sc_data:
                for inning in sc_data['scorecard']:
                    st.markdown(f"**🏏 {inning.get('batteamname', 'Team')} &nbsp; {inning.get('score',0)}-{inning.get('wickets',0)}**")
                    if inning.get('batsman'):
                        df_bat = pd.DataFrame(inning.get('batsman'))
                        st.dataframe(df_bat[['name','outdec','runs','balls','fours','sixes','strkrate']], use_container_width=True, hide_index=True)
                    if inning.get('bowler'):
                        df_bowl = pd.DataFrame(inning.get('bowler'))
                        st.dataframe(df_bowl[['name','overs','maidens','runs','wickets','economy']], use_container_width=True, hide_index=True)
            else:
                st.info("📭 Detailed scorecard unavailable for this match.")

    except Exception as e:
        st.error(f"Error loading match: {e}")

def render_series(series, is_live, filter_completed=False):
    """Renders a series header and its nested matches."""
    if 'seriesAdWrapper' not in series:
        return
    s_data      = series['seriesAdWrapper']
    series_name = s_data.get('seriesName', 'Unknown Series')
    
    matches_list = s_data.get('matches', [])
    
    # When filtering for live tab, skip entire series if it has no live matches
    if filter_completed:
        matches_list = [
            m for m in matches_list
            if str(m.get('matchInfo', {}).get('state', '')).lower() not in ('complete', 'completed', 'result')
            and 'won' not in str(m.get('matchInfo', {}).get('status', '')).lower()
            and 'drawn' not in str(m.get('matchInfo', {}).get('status', '')).lower()
        ]
        if not matches_list:
            return  # Don't render the series header if no live matches remain
    
    st.markdown(f"<div class='series-header'>🏆 {series_name}</div>", unsafe_allow_html=True)
    for match_obj in matches_list:
        render_match(match_obj, is_live)

def render_matches_ui(live_data, is_live=True):
    """Main routing wrapper with format filter."""
    if not live_data:
        st.markdown("""
        <div class='card' style='text-align:center; padding:2.5rem;'>
            <div style='font-size:2.5rem;'>📡</div>
            <div style='font-size:1rem; font-weight:600; color:rgba(255,255,255,0.7); margin-top:0.5rem;'>API Unavailable</div>
            <div style='font-size:0.82rem; color:rgba(255,255,255,0.4); margin-top:0.3rem;'>Check your RapidAPI key in .env or rate limit has been reached.</div>
        </div>
        """, unsafe_allow_html=True)
        return

    matches_array = live_data.get('typeMatches', [])
    if not matches_array:
        st.markdown("""
        <div class='card' style='text-align:center; padding:2.5rem;'>
            <div style='font-size:2.5rem;'>🕐</div>
            <div style='font-size:1rem; font-weight:600; color:rgba(255,255,255,0.7); margin-top:0.5rem;'>No matches right now</div>
            <div style='font-size:0.82rem; color:rgba(255,255,255,0.4); margin-top:0.3rem;'>Check back later or switch to the Recent tab.</div>
        </div>
        """, unsafe_allow_html=True)
        return

    # Format filter pills
    dynamic_options = ["All"]
    _types = [m.get("matchType", "Unknown") for m in matches_array if "matchType" in m]
    dynamic_options.extend(list(dict.fromkeys(_types)))

    selected_filter = st.radio(
        "Format Filter:", options=dynamic_options,
        horizontal=True, label_visibility="collapsed",
        key=f"filter_{is_live}"
    )
    fancy_divider()

    for match_format in matches_array:
        current_format = match_format.get('matchType', 'Unknown')
        if selected_filter != "All" and current_format.lower() != selected_filter.lower():
            continue
        for series in match_format.get('seriesMatches', []):
            render_series(series, is_live, filter_completed=(is_live == "live"))

    # Show a message if the live tab is empty after filtering
    if is_live == "live":
        all_series = [
            s for mf in matches_array
            for s in mf.get('seriesMatches', [])
            if 'seriesAdWrapper' in s
        ]
        truly_live = [
            m for s in all_series
            for m in s['seriesAdWrapper'].get('matches', [])
            if str(m.get('matchInfo', {}).get('state', '')).lower() not in ('complete','completed','result')
            and 'won' not in str(m.get('matchInfo', {}).get('status', '')).lower()
        ]
        if not truly_live:
            st.markdown("""
            <div class='card' style='text-align:center; padding:2.5rem;'>
                <div style='font-size:2.5rem;'>🕐</div>
                <div style='font-size:1rem; font-weight:600; color:rgba(255,255,255,0.7); margin-top:0.5rem;'>No live matches right now</div>
                <div style='font-size:0.82rem; color:rgba(255,255,255,0.4); margin-top:0.3rem;'>Check the <strong>Recent</strong> tab for just-concluded matches.</div>
            </div>
            """, unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_live, tab_recent, tab_upcoming = st.tabs(["🔴  Live", "🕐  Recent", "📅  Upcoming"])

with tab_live:
    render_matches_ui(fetch_live_matches(), is_live="live")

with tab_recent:
    render_matches_ui(fetch_recent_matches(), is_live="recent")

with tab_upcoming:
    render_matches_ui(fetch_upcoming_matches(), is_live="upcoming")
