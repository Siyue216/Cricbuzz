"""
Cricbuzz LiveStats — Top Stats / ICC Rankings  (UI v2)
All backend logic preserved. Purely presentational upgrade.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from utils.api_client import fetch_icc_rankings
from utils.ui_styles import inject_global_css, render_sidebar, page_header, fancy_divider, kpi_card, section_label

st.set_page_config(page_title="Top Stats · Cricbuzz LiveStats", page_icon="📊", layout="wide")
inject_global_css()
render_sidebar()

page_header("📊", "ICC Global Rankings",
            "Live worldwide player ratings · Batsmen · Bowlers · All-Rounders")

# ── Controls ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class='card' style='margin-bottom:1.5rem;'>
    <div class='section-label'>🎛️ RANKING PARAMETERS</div>
""", unsafe_allow_html=True)
col1, col2, col3 = st.columns([1, 1, 0.6])
with col1:
    format_type = st.selectbox("Cricket Format", ["ODI", "TEST", "T20"],
                               help="Select the format to view rankings for").lower()
with col2:
    category = st.selectbox("Player Category", ["Batsmen", "Bowlers", "AllRounders"],
                            help="Select the type of rankings to display").lower()
with col3:
    st.markdown("<div style='padding-top:1.7rem;'></div>", unsafe_allow_html=True)
    fetch_btn = st.button("🚀 Fetch Rankings", type="primary", use_container_width=True)
st.markdown("</div>", unsafe_allow_html=True)

# ── Fetch & Render ────────────────────────────────────────────────────────────
if fetch_btn:
    placeholder = st.empty()
    placeholder.markdown(f"""
    <div class='card' style='text-align:center; padding:2rem;'>
        <div style='font-size:2rem;'>📡</div>
        <div style='font-size:0.9rem; color:rgba(255,255,255,0.6); margin-top:0.5rem;'>
            Synchronizing with ICC global servers for <strong>{format_type.upper()} {category.capitalize()}</strong>...
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.spinner(""):
        ranking_data = fetch_icc_rankings(category=category, format_type=format_type)

    placeholder.empty()

    if not ranking_data:
        st.error("❌ Could not retrieve rankings. Check your API key or try again later.")
    else:
        rankings_array = ranking_data.get('rank', [])
        if not rankings_array:
            st.markdown("""
            <div class='card' style='text-align:center; padding:2.5rem;'>
                <div style='font-size:2rem;'>📭</div>
                <div style='font-size:1rem; font-weight:600; color:rgba(255,255,255,0.7); margin-top:0.5rem;'>No ranking data available</div>
                <div style='font-size:0.82rem; color:rgba(255,255,255,0.4); margin-top:0.3rem;'>
                    No data found for this format + category combination. Try a different selection.
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            # ── DATA PROCESSING (backend unchanged) ────────────────────────
            player_records = []
            for entry in rankings_array:
                player_records.append({
                    "Rank":    entry.get("rank"),
                    "Player":  entry.get("name"),
                    "Country": entry.get("country"),
                    "Rating":  entry.get("rating"),
                    "Trend":   entry.get("trend", "-")
                })

            df_ranks             = pd.DataFrame(player_records)
            df_ranks["Rank"]     = pd.to_numeric(df_ranks["Rank"], errors="coerce")
            df_ranks             = df_ranks.sort_values(by="Rank").reset_index(drop=True)

            def format_trend(trend):
                t = str(trend).strip().lower()
                if t == "up":   return "🔼"
                if t == "down": return "🔽"
                return "➖"

            df_ranks["Trend"] = df_ranks["Trend"].apply(format_trend)

            # ── TOP 3 KPI CARDS ───────────────────────────────────────────
            section_label(f"🏆 TOP 3 {category.upper()} · {format_type.upper()}")
            kc1, kc2, kc3 = st.columns(3)
            medals = [("🥇", "#1 Player"), ("🥈", "#2 Player"), ("🥉", "#3 Player")]
            if len(df_ranks) >= 3:
                for col, (medal, label), idx in zip([kc1, kc2, kc3], medals, range(3)):
                    row = df_ranks.iloc[idx]
                    with col:
                        kpi_card(
                            medal    = medal,
                            label    = label,
                            player_name = str(row['Player']),
                            country  = str(row['Country']),
                            rating   = str(row['Rating'])
                        )

            fancy_divider()

            # ── FULL LEADERBOARD TABLE ─────────────────────────────────────
            section_label(f"📋 FULL {format_type.upper()} {category.upper()} LEADERBOARD")

            def highlight_top(row):
                if row.name < 3:
                    return ['background-color: rgba(255,200,0,0.15)'] * len(row)
                return [''] * len(row)

            st.dataframe(
                df_ranks.style.apply(highlight_top, axis=1),
                use_container_width=True, hide_index=True
            )

            # ── CHART (Plotly) ─────────────────────────────────────────────
            fancy_divider()
            section_label("⚡ RATINGS DISTRIBUTION · TOP 10")
            df_top10 = df_ranks.head(10).copy()
            df_top10['Rating'] = pd.to_numeric(df_top10['Rating'], errors='coerce')

            fig = px.bar(
                df_top10, x='Player', y='Rating',
                color='Rating',
                color_continuous_scale='Oranges',
                template='plotly_dark',
                labels={'Rating': 'ICC Rating', 'Player': ''},
                hover_data=['Country', 'Trend'],
            )
            fig.update_layout(
                coloraxis_showscale=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(t=20, b=10, l=0, r=0),
                xaxis=dict(tickangle=-30),
                font=dict(family='Inter', color='rgba(255,255,255,0.7)'),
            )
            fig.update_traces(marker_line_width=0)
            st.plotly_chart(fig, use_container_width=True)

            # ── Export ─────────────────────────────────────────────────────
            st.download_button(
                "⬇️ Export CSV",
                data=df_ranks.to_csv(index=False).encode('utf-8'),
                file_name=f"icc_{format_type}_{category}_rankings.csv",
                mime="text/csv"
            )
else:
    # Empty state before first fetch
    st.markdown("""
    <div class='card' style='text-align:center; padding:3rem;'>
        <div style='font-size:3rem; margin-bottom:0.8rem;'>🌍</div>
        <div style='font-size:1.1rem; font-weight:600; color:rgba(255,255,255,0.7);'>
            Select a format and category, then click <strong style='color:#f7971e;'>Fetch Rankings</strong>
        </div>
        <div style='font-size:0.82rem; color:rgba(255,255,255,0.35); margin-top:0.4rem;'>
            Live ICC rankings powered by Cricbuzz API via RapidAPI
        </div>
    </div>
    """, unsafe_allow_html=True)
