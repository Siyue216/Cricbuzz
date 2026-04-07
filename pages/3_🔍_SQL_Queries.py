"""
Cricbuzz LiveStats — SQL Analytics Sandbox  (UI v2)
All 25 queries preserved. Purely presentational upgrade.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from utils.db_connection import get_db_connection
from utils.ui_styles import inject_global_css, render_sidebar, page_header, fancy_divider, section_label

st.set_page_config(page_title="SQL Analytics · Cricbuzz LiveStats", page_icon="🔍", layout="wide")
inject_global_css()
render_sidebar()

page_header("🔍", "SQL Analytics Sandbox",
            "Execute 25 analytical queries · Beginner → Intermediate → Advanced")

# ── Query Catalog (backend unchanged) ─────────────────────────────────────────
SQL_CATALOG = {
    "🟢 Beginner Level": {
        "Q01 · All Players with Team Name": {
            "sql": """SELECT p.full_name, p.playing_role, p.batting_style, p.bowling_style, t.team_name
FROM players p
JOIN teams t ON p.team_id = t.team_id
ORDER BY t.team_name, p.full_name""",
            "chart": None,
            "desc": "Simple JOIN between players and teams. Lists every registered player with their team."
        },
        "Q02 · Large-Capacity Venues (>30k)": {
            "sql": """SELECT venue_name, city, country, capacity
FROM venues
WHERE capacity > 30000
ORDER BY capacity DESC""",
            "chart": ("bar", "venue_name", "capacity", "Venue Capacity"),
            "desc": "Filter venues by capacity threshold. Useful for scheduling major events."
        },
        "Q03 · Total Wins Per Team": {
            "sql": """SELECT t.team_name, COUNT(m.match_id) AS total_wins
FROM matches m
JOIN teams t ON m.winner_team_id = t.team_id
GROUP BY t.team_name
ORDER BY total_wins DESC""",
            "chart": ("bar", "team_name", "total_wins", "Total Wins by Team"),
            "desc": "Aggregates match results to compute win counts per team."
        },
        "Q04 · Player Count by Playing Role": {
            "sql": """SELECT playing_role, COUNT(player_id) AS total_players
FROM players
GROUP BY playing_role
ORDER BY total_players DESC""",
            "chart": ("pie", "playing_role", "total_players", "Players by Role"),
            "desc": "Group players by their designated playing roles."
        },
        "Q05 · Matches by Format": {
            "sql": """SELECT format, COUNT(*) AS total_matches
FROM matches
GROUP BY format
ORDER BY total_matches DESC""",
            "chart": ("pie", "format", "total_matches", "Match Distribution by Format"),
            "desc": "High-level breakdown of match count across formats (Test/ODI/T20)."
        },
        "Q06 · Toss Decision Frequency": {
            "sql": """SELECT toss_decision, COUNT(*) AS count
FROM matches
WHERE toss_decision IS NOT NULL
GROUP BY toss_decision""",
            "chart": ("pie", "toss_decision", "count", "Toss Decisions"),
            "desc": "How often teams choose to bat or bowl after winning the toss."
        },
        "Q07 · Players Born After 1995": {
            "sql": """SELECT full_name, nationality, dob, playing_role
FROM players
WHERE dob > '1995-01-01'
ORDER BY dob DESC""",
            "chart": None,
            "desc": "Identify the young generation of cricketers in the database."
        },
        "Q08 · Matches Won by Batting First": {
            "sql": """SELECT t.team_name, COUNT(*) AS wins_batting_first
FROM matches m
JOIN teams t ON m.winner_team_id = t.team_id
WHERE m.toss_decision = 'bat first'
  AND m.toss_winner_id = m.winner_team_id
GROUP BY t.team_name
ORDER BY wins_batting_first DESC""",
            "chart": ("bar", "team_name", "wins_batting_first", "Wins When Batting First"),
            "desc": "Teams that successfully converted a decision to bat into a win."
        },
    },
    "🟡 Intermediate Level": {
        "Q09 · Top 10 Run Scorers": {
            "sql": """SELECT p.full_name, t.team_name,
       SUM(pf.runs_scored)  AS total_runs,
       SUM(pf.balls_faced)  AS total_balls,
       SUM(pf.fours)        AS total_fours,
       SUM(pf.sixes)        AS total_sixes,
       ROUND(SUM(pf.runs_scored)*100.0/NULLIF(SUM(pf.balls_faced),0),2) AS strike_rate
FROM performances pf
JOIN players p ON pf.player_id = p.player_id
JOIN teams   t ON p.team_id    = t.team_id
GROUP BY p.player_id
ORDER BY total_runs DESC LIMIT 10""",
            "chart": ("bar", "full_name", "total_runs", "Top 10 Run Scorers"),
            "desc": "Highest-run contributors with computed strike rate across all matches."
        },
        "Q10 · Top Wicket Takers": {
            "sql": """SELECT p.full_name, t.team_name,
       SUM(pf.wickets_taken) AS total_wickets,
       ROUND(SUM(pf.runs_conceded)*1.0/NULLIF(SUM(pf.overs_bowled),0),2) AS economy,
       ROUND(SUM(pf.overs_bowled)*6.0/NULLIF(SUM(pf.wickets_taken),0),2) AS bowling_average
FROM performances pf
JOIN players p ON pf.player_id = p.player_id
JOIN teams   t ON p.team_id    = t.team_id
WHERE pf.wickets_taken > 0
GROUP BY p.player_id
ORDER BY total_wickets DESC LIMIT 10""",
            "chart": ("bar", "full_name", "total_wickets", "Top 10 Wicket Takers"),
            "desc": "Bowler rankings with economy and bowling average."
        },
        "Q11 · Toss Win → Match Win Correlation": {
            "sql": """SELECT toss_decision,
    COUNT(*) AS total_matches,
    SUM(CASE WHEN toss_winner_id=winner_team_id THEN 1 ELSE 0 END) AS toss_winner_also_won,
    ROUND(SUM(CASE WHEN toss_winner_id=winner_team_id THEN 1 ELSE 0 END)*100.0/COUNT(*),1) AS win_pct
FROM matches WHERE toss_decision IS NOT NULL
GROUP BY toss_decision""",
            "chart": ("bar", "toss_decision", "win_pct", "Toss → Win % by Decision"),
            "desc": "Does winning the toss translate to winning the match?"
        },
        "Q12 · All-Rounder Identification": {
            "sql": """SELECT p.full_name, t.team_name,
       SUM(pf.runs_scored)   AS career_runs,
       SUM(pf.wickets_taken) AS career_wickets
FROM players p
JOIN performances pf ON p.player_id = pf.player_id
JOIN teams t ON p.team_id = t.team_id
GROUP BY p.player_id
HAVING career_runs >= 100 AND career_wickets >= 5
ORDER BY career_runs DESC""",
            "chart": ("scatter", "career_runs", "career_wickets", "All-Rounder Map"),
            "desc": "Players meeting both batting (100+ runs) and bowling (5+ wickets) thresholds."
        },
        "Q13 · Matches per Venue": {
            "sql": """SELECT v.venue_name, v.city,
       COUNT(m.match_id) AS matches_hosted,
       AVG(m.victory_margin) AS avg_margin
FROM matches m JOIN venues v ON m.venue_id=v.venue_id
GROUP BY v.venue_id ORDER BY matches_hosted DESC""",
            "chart": ("bar", "venue_name", "matches_hosted", "Matches Hosted per Venue"),
            "desc": "Venue-level match statistics with average victory margin."
        },
        "Q14 · Strike Rate by Format": {
            "sql": """SELECT p.full_name, m.format,
       SUM(pf.runs_scored) AS runs,
       SUM(pf.balls_faced) AS balls,
       ROUND(SUM(pf.runs_scored)*100.0/NULLIF(SUM(pf.balls_faced),0),2) AS strike_rate
FROM performances pf
JOIN players p ON pf.player_id=p.player_id
JOIN matches  m ON pf.match_id=m.match_id
GROUP BY p.player_id, m.format HAVING balls>0
ORDER BY m.format, strike_rate DESC""",
            "chart": None,
            "desc": "Cross-format strike rate comparison."
        },
        "Q15 · Head-to-Head Win Record": {
            "sql": """SELECT t1.team_name AS team, t2.team_name AS opponent,
       COUNT(m.match_id) AS total_matches,
       SUM(CASE WHEN m.winner_team_id=t1.team_id THEN 1 ELSE 0 END) AS wins
FROM matches m
JOIN teams t1 ON (m.team1_id=t1.team_id OR m.team2_id=t1.team_id)
JOIN teams t2 ON (m.team1_id=t2.team_id OR m.team2_id=t2.team_id)
WHERE t1.team_id != t2.team_id
GROUP BY t1.team_id, t2.team_id ORDER BY wins DESC LIMIT 20""",
            "chart": None,
            "desc": "Head-to-head win matrix for each team pairing."
        },
        "Q16 · Highest Score per Match": {
            "sql": """SELECT m.match_description, m.format, p.full_name,
       MAX(pf.runs_scored) AS highest_score, pf.balls_faced
FROM performances pf
JOIN players p ON pf.player_id=p.player_id
JOIN matches  m ON pf.match_id=m.match_id
GROUP BY m.match_id ORDER BY highest_score DESC""",
            "chart": ("bar", "full_name", "highest_score", "Highest Score per Match"),
            "desc": "Standout batting performance in each recorded match."
        },
    },
    "🔴 Advanced Level": {
        "Q17 · Player Rankings (Window Function)": {
            "sql": """SELECT full_name, team_name, total_runs,
       RANK() OVER (ORDER BY total_runs DESC)    AS run_rank,
       RANK() OVER (ORDER BY total_wickets DESC) AS wicket_rank
FROM (
    SELECT p.full_name, t.team_name,
           SUM(pf.runs_scored)   AS total_runs,
           SUM(pf.wickets_taken) AS total_wickets
    FROM performances pf
    JOIN players p ON pf.player_id=p.player_id
    JOIN teams   t ON p.team_id=t.team_id
    GROUP BY p.player_id
)""",
            "chart": ("bar", "full_name", "total_runs", "Player Run Rankings"),
            "desc": "RANK() window function ranks players simultaneously by runs and wickets."
        },
        "Q18 · Cumulative Runs CTE": {
            "sql": """WITH player_totals AS (
    SELECT p.full_name, m.match_date,
           SUM(pf.runs_scored) AS match_runs
    FROM performances pf
    JOIN players p ON pf.player_id=p.player_id
    JOIN matches  m ON pf.match_id=m.match_id
    GROUP BY p.player_id, m.match_id
)
SELECT full_name, match_date, match_runs,
       SUM(match_runs) OVER (
           PARTITION BY full_name ORDER BY match_date
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS cumulative_runs
FROM player_totals ORDER BY full_name, match_date""",
            "chart": None,
            "desc": "CTE + Window: rolling cumulative run totals per player over time."
        },
        "Q19 · Economy Percentile Ranking": {
            "sql": """WITH bowling_stats AS (
    SELECT p.full_name,
           ROUND(SUM(pf.runs_conceded)*1.0/NULLIF(SUM(pf.overs_bowled),0),2) AS economy
    FROM performances pf JOIN players p ON pf.player_id=p.player_id
    WHERE pf.overs_bowled>0 GROUP BY p.player_id
)
SELECT full_name, economy,
       ROUND(PERCENT_RANK() OVER (ORDER BY economy)*100,1) AS economy_percentile
FROM bowling_stats ORDER BY economy ASC""",
            "chart": ("bar", "full_name", "economy", "Economy Rate by Bowler"),
            "desc": "PERCENT_RANK positions each bowler's economy in the global distribution."
        },
        "Q20 · Composite Power Score": {
            "sql": """SELECT p.full_name, t.team_name,
       SUM(pf.runs_scored) AS runs,
       SUM(pf.wickets_taken) AS wickets,
       SUM(pf.catches) AS catches,
       ROUND((SUM(pf.runs_scored)*0.5)+(SUM(pf.wickets_taken)*20)+(SUM(pf.catches)*5),1) AS power_score
FROM performances pf
JOIN players p ON pf.player_id=p.player_id
JOIN teams   t ON p.team_id=t.team_id
GROUP BY p.player_id ORDER BY power_score DESC""",
            "chart": ("bar", "full_name", "power_score", "Composite Power Score"),
            "desc": "Weighted multi-dimensional ranking: runs + wickets + catches."
        },
        "Q21 · Batting Consistency (Std Dev)": {
            "sql": """SELECT p.full_name,
       COUNT(pf.performance_id) AS innings,
       ROUND(AVG(pf.runs_scored),1) AS avg_runs,
       ROUND(SQRT(AVG(pf.runs_scored*pf.runs_scored)-AVG(pf.runs_scored)*AVG(pf.runs_scored)),1) AS std_dev_runs
FROM performances pf JOIN players p ON pf.player_id=p.player_id
GROUP BY p.player_id HAVING innings>=3 ORDER BY std_dev_runs ASC""",
            "chart": ("scatter", "avg_runs", "std_dev_runs", "Consistency Analysis"),
            "desc": "Standard deviation of runs — lower = more consistent batter."
        },
        "Q22 · Toss Impact CTE": {
            "sql": """WITH toss_outcomes AS (
    SELECT toss_decision, toss_winner_id, winner_team_id,
           CASE WHEN toss_winner_id=winner_team_id THEN 1 ELSE 0 END AS toss_converted
    FROM matches WHERE toss_decision IS NOT NULL
)
SELECT toss_decision, COUNT(*) AS total,
       SUM(toss_converted) AS converted,
       ROUND(AVG(toss_converted)*100,1) AS conversion_rate_pct
FROM toss_outcomes GROUP BY toss_decision""",
            "chart": ("bar", "toss_decision", "conversion_rate_pct", "Toss Conversion Rate %"),
            "desc": "CTE analysis of toss decision → match win conversion rates."
        },
        "Q23 · Venue Scoring Efficiency": {
            "sql": """SELECT v.venue_name,
       COUNT(DISTINCT m.match_id) AS matches,
       SUM(pf.runs_scored) AS total_runs,
       ROUND(SUM(pf.runs_scored)*1.0/NULLIF(COUNT(DISTINCT m.match_id),0),1) AS avg_runs_per_match
FROM performances pf
JOIN matches m ON pf.match_id=m.match_id
JOIN venues  v ON m.venue_id=v.venue_id
GROUP BY v.venue_id ORDER BY avg_runs_per_match DESC""",
            "chart": ("bar", "venue_name", "avg_runs_per_match", "Avg Runs per Match by Venue"),
            "desc": "Identifies high-scoring grounds — vital for fantasy cricket strategy."
        },
        "Q24 · Form Index (Last 5 Matches)": {
            "sql": """WITH recent_perfs AS (
    SELECT pf.player_id, m.match_date, pf.runs_scored,
           ROW_NUMBER() OVER (PARTITION BY pf.player_id ORDER BY m.match_date DESC) AS recency_rank
    FROM performances pf JOIN matches m ON pf.match_id=m.match_id
)
SELECT p.full_name, t.team_name,
       ROUND(AVG(runs_scored),1) AS recent_avg_runs
FROM recent_perfs rp
JOIN players p ON rp.player_id=p.player_id
JOIN teams   t ON p.team_id=t.team_id
WHERE recency_rank<=5 GROUP BY rp.player_id ORDER BY recent_avg_runs DESC""",
            "chart": ("bar", "full_name", "recent_avg_runs", "Recent Form (Last 5 Matches)"),
            "desc": "ROW_NUMBER + CTE: rolling 5-match form average per player."
        },
        "Q25 · Multi-Format Runs Pivot": {
            "sql": """SELECT p.full_name,
       SUM(CASE WHEN m.format='Test' THEN pf.runs_scored ELSE 0 END) AS test_runs,
       SUM(CASE WHEN m.format='ODI'  THEN pf.runs_scored ELSE 0 END) AS odi_runs,
       SUM(CASE WHEN m.format='T20'  THEN pf.runs_scored ELSE 0 END) AS t20_runs,
       SUM(pf.runs_scored) AS total_runs
FROM performances pf
JOIN players p ON pf.player_id=p.player_id
JOIN matches  m ON pf.match_id=m.match_id
GROUP BY p.player_id ORDER BY total_runs DESC""",
            "chart": None,
            "desc": "Conditional aggregation: PIVOT-style side-by-side format run comparison."
        },
    }
}

# ── Tier selector ─────────────────────────────────────────────────────────────
badge_map = {
    "🟢 Beginner Level":     ("badge-beginner",     "8 queries"),
    "🟡 Intermediate Level": ("badge-intermediate", "8 queries"),
    "🔴 Advanced Level":     ("badge-advanced",     "9 queries"),
}
col_tier, col_q = st.columns([0.35, 0.65])
with col_tier:
    selected_tier = st.selectbox("Complexity Tier", list(SQL_CATALOG.keys()), label_visibility="collapsed")
    badge_class, badge_count = badge_map[selected_tier]
    st.markdown(f"<span class='{badge_class}'>{selected_tier} &nbsp; ({badge_count})</span>", unsafe_allow_html=True)

queries_in_tier = SQL_CATALOG[selected_tier]

with col_q:
    selected_q = st.selectbox("Select Query", list(queries_in_tier.keys()), label_visibility="collapsed")

query_obj = queries_in_tier[selected_q]

# ── Query card ────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class='card' style='margin:1rem 0;'>
    <div class='section-label'>📌 DESCRIPTION</div>
    <div style='font-size:0.9rem; color:rgba(255,255,255,0.75); margin-bottom:0.8rem;'>{query_obj['desc']}</div>
    <div class='section-label'>🖥️ SQL QUERY</div>
    <div class='sql-code-block'>{query_obj['sql']}</div>
</div>
""", unsafe_allow_html=True)

col_run, col_dl = st.columns([0.2, 0.8])
with col_run:
    run_btn = st.button("▶️  Execute Query", type="primary", use_container_width=True)

# ── Execute ───────────────────────────────────────────────────────────────────
if run_btn:
    try:
        conn = get_db_connection()
        df   = pd.read_sql(query_obj["sql"], conn)
        conn.close()

        if df.empty:
            st.markdown("""
            <div class='card' style='text-align:center; padding:2rem;'>
                <div style='font-size:2rem;'>📭</div>
                <div style='font-size:0.9rem; color:rgba(255,255,255,0.6); margin-top:0.5rem;'>
                    Query ran successfully but returned no rows. Try seeding more data.
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style='display:flex; align-items:center; gap:0.5rem; margin-bottom:0.6rem;'>
                <span style='background:rgba(86,211,100,0.15); color:#56d364; border:1px solid rgba(86,211,100,0.3); border-radius:20px; padding:2px 12px; font-size:0.75rem; font-weight:700;'>
                    ✓ {len(df)} row(s) returned
                </span>
            </div>
            """, unsafe_allow_html=True)

            st.dataframe(df, use_container_width=True, hide_index=True)

            # Auto-chart
            chart_cfg = query_obj.get("chart")
            if chart_cfg and len(df) >= 2:
                c_type, x_col, y_col, title = chart_cfg
                fancy_divider()
                section_label(f"📊 {title.upper()}")
                try:
                    if c_type == "bar":
                        fig = px.bar(df, x=x_col, y=y_col, title="",
                                     color=y_col, color_continuous_scale="Oranges",
                                     template="plotly_dark")
                    elif c_type == "pie":
                        fig = px.pie(df, names=x_col, values=y_col, title="",
                                     template="plotly_dark",
                                     color_discrete_sequence=px.colors.qualitative.Set3)
                    elif c_type == "scatter":
                        fig = px.scatter(df, x=x_col, y=y_col, title="",
                                         text="full_name" if "full_name" in df.columns else None,
                                         template="plotly_dark",
                                         color_discrete_sequence=["#f7971e"])
                    fig.update_layout(
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        margin=dict(t=10, b=20, l=0, r=0),
                        coloraxis_showscale=False,
                        font=dict(family='Inter', color='rgba(255,255,255,0.7)')
                    )
                    st.plotly_chart(fig, use_container_width=True)
                except Exception:
                    pass

            fancy_divider()
            st.download_button(
                "⬇️  Export CSV",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name=f"{selected_q.replace(' ', '_')}.csv",
                mime="text/csv"
            )
    except Exception as e:
        st.error(f"❌ SQL Error: {e}")
