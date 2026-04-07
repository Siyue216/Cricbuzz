"""
Cricbuzz LiveStats — CRUD Operations  (UI v2)
All backend logic preserved. Purely presentational upgrade.
"""
import streamlit as st
import pandas as pd
from utils.db_connection import get_db_connection
from utils.ui_styles import inject_global_css, render_sidebar, page_header, fancy_divider, section_label

st.set_page_config(page_title="Data Manager · Cricbuzz LiveStats", page_icon="⚙️", layout="wide")
inject_global_css()
render_sidebar()

page_header("⚙️", "Data Management Console",
            "Create · Read · Update · Delete records in the cricbuzz.db database")

# ── Helpers (backend unchanged) ───────────────────────────────────────────────
def load_players():
    conn = get_db_connection()
    df = pd.read_sql("""
        SELECT p.player_id, p.full_name, t.team_name, p.playing_role,
               p.batting_style, p.bowling_style, p.nationality, p.dob
        FROM players p LEFT JOIN teams t ON p.team_id = t.team_id
        ORDER BY t.team_name, p.full_name
    """, conn)
    conn.close()
    return df

def load_teams():
    conn = get_db_connection()
    df = pd.read_sql("SELECT * FROM teams ORDER BY team_name", conn)
    conn.close()
    return df

def load_matches():
    conn = get_db_connection()
    df = pd.read_sql("""
        SELECT m.match_id, m.match_description, m.format, m.series_name, m.match_date,
               v.venue_name, t1.team_name AS team1, t2.team_name AS team2,
               tw.team_name AS toss_winner, m.toss_decision,
               wt.team_name AS winner, m.victory_margin, m.victory_type
        FROM matches m
        LEFT JOIN venues v  ON m.venue_id      = v.venue_id
        LEFT JOIN teams  t1 ON m.team1_id       = t1.team_id
        LEFT JOIN teams  t2 ON m.team2_id       = t2.team_id
        LEFT JOIN teams  tw ON m.toss_winner_id = tw.team_id
        LEFT JOIN teams  wt ON m.winner_team_id = wt.team_id
        ORDER BY m.match_date DESC
    """, conn)
    conn.close()
    return df

# ── Main Tabs ─────────────────────────────────────────────────────────────────
tab_players, tab_teams, tab_matches = st.tabs(["🏏  Players", "🌍  Teams", "🏟️  Matches"])

# ═══════════════════════════ PLAYERS ════════════════════════════════════════
with tab_players:
    p_read, p_create, p_update, p_delete = st.tabs(
        ["📖 View Roster", "➕ Add Player", "✏️ Edit Player", "🗑️ Delete Player"]
    )

    # READ
    with p_read:
        section_label("👥 REGISTERED PLAYERS")
        df_p = load_players()
        if df_p.empty:
            st.markdown("<div class='card' style='text-align:center;padding:2rem;'>No players registered yet. Use <strong>Add Player</strong> to get started.</div>", unsafe_allow_html=True)
        else:
            c1, c2 = st.columns(2)
            teams_list = ["All"] + sorted(df_p["team_name"].dropna().unique().tolist())
            roles_list = ["All"] + sorted(df_p["playing_role"].dropna().unique().tolist())
            team_filter = c1.selectbox("Filter by Team", teams_list, key="p_team_f")
            role_filter = c2.selectbox("Filter by Role", roles_list, key="p_role_f")
            df_view = df_p.copy()
            if team_filter != "All": df_view = df_view[df_view["team_name"] == team_filter]
            if role_filter != "All": df_view = df_view[df_view["playing_role"] == role_filter]
            st.markdown(f"<span class='stat-pill'>📋 {len(df_view)} player(s)</span>", unsafe_allow_html=True)
            st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
            st.dataframe(df_view.drop(columns=["player_id"]), use_container_width=True, hide_index=True)

    # CREATE
    with p_create:
        section_label("➕ REGISTER NEW PLAYER")
        teams_df = load_teams()
        team_map = dict(zip(teams_df["team_name"], teams_df["team_id"]))
        with st.form("create_player", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                name        = st.text_input("Full Name *", placeholder="e.g., Virat Kohli")
                role        = st.selectbox("Playing Role *", ["Top-Order Batsman","Middle-Order Batsman","Wicket-Keeper","Pace Bowler","Spin Bowler","All-Rounder"])
                batting     = st.selectbox("Batting Style *", ["Right-Handed","Left-Handed"])
                nationality = st.text_input("Nationality", placeholder="e.g., Indian")
            with col2:
                team_name   = st.selectbox("Team *", list(team_map.keys()))
                bowling     = st.selectbox("Bowling Style *", ["Right-arm fast","Right-arm medium","Right-arm offbreak","Left-arm fast","Left-arm orthodox","None"])
                dob         = st.date_input("Date of Birth")
            if st.form_submit_button("➕ Register Player", type="primary"):
                if not name.strip():
                    st.error("⚠️ Player name is required.")
                else:
                    try:
                        conn = get_db_connection()
                        conn.execute(
                            "INSERT INTO players (team_id,full_name,playing_role,batting_style,bowling_style,dob,nationality) VALUES (?,?,?,?,?,?,?)",
                            (team_map[team_name], name.strip(), role, batting, bowling, str(dob), nationality)
                        )
                        conn.commit(); conn.close()
                        st.success(f"✅ **{name}** registered successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Database error: {e}")

    # UPDATE
    with p_update:
        section_label("✏️ EDIT PLAYER PROFILE")
        df_p2 = load_players()
        if df_p2.empty:
            st.info("No players to edit.")
        else:
            sel_name  = st.selectbox("Select Player", df_p2["full_name"].tolist(), key="upd_sel")
            target    = df_p2[df_p2["full_name"] == sel_name].iloc[0]
            teams_df2 = load_teams()
            team_map2 = dict(zip(teams_df2["team_name"], teams_df2["team_id"]))
            cur_team  = target["team_name"] if target["team_name"] in team_map2 else list(team_map2.keys())[0]
            with st.form("update_player"):
                col1, col2 = st.columns(2)
                with col1:
                    up_name = st.text_input("Full Name",      value=str(target["full_name"]))
                    up_role = st.text_input("Playing Role",   value=str(target["playing_role"] or ""))
                    up_bat  = st.text_input("Batting Style",  value=str(target["batting_style"] or ""))
                    up_nat  = st.text_input("Nationality",    value=str(target["nationality"] or ""))
                with col2:
                    up_team = st.selectbox("Team", list(team_map2.keys()), index=list(team_map2.keys()).index(cur_team))
                    up_bowl = st.text_input("Bowling Style",  value=str(target["bowling_style"] or ""))
                if st.form_submit_button("💾 Save Changes", type="primary"):
                    try:
                        conn = get_db_connection()
                        conn.execute(
                            "UPDATE players SET full_name=?,playing_role=?,batting_style=?,bowling_style=?,team_id=?,nationality=? WHERE player_id=?",
                            (up_name, up_role, up_bat, up_bowl, team_map2[up_team], up_nat, int(target["player_id"]))
                        )
                        conn.commit(); conn.close()
                        st.success("✅ Player updated successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error: {e}")

    # DELETE
    with p_delete:
        section_label("🗑️ REMOVE PLAYER")
        df_p3 = load_players()
        if df_p3.empty:
            st.info("No players to remove.")
        else:
            st.markdown("<div class='danger-zone'>", unsafe_allow_html=True)
            del_name = st.selectbox("Select Player to Remove", df_p3["full_name"].tolist(), key="del_p")
            st.warning(f"⚠️ This will permanently delete **{del_name}** and all associated performance records.")
            confirm  = st.checkbox("I understand this action cannot be undone")
            if st.button("🗑️ Delete Permanently", type="primary", disabled=not confirm):
                try:
                    del_row = df_p3[df_p3["full_name"] == del_name].iloc[0]
                    conn = get_db_connection()
                    conn.execute("DELETE FROM performances WHERE player_id=?", (int(del_row["player_id"]),))
                    conn.execute("DELETE FROM players WHERE player_id=?", (int(del_row["player_id"]),))
                    conn.commit(); conn.close()
                    st.success(f"✅ **{del_name}** removed from the database.")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error: {e}")
            st.markdown("</div>", unsafe_allow_html=True)


# ═══════════════════════════ TEAMS ═══════════════════════════════════════════
with tab_teams:
    t_read, t_create, t_delete = st.tabs(["📖 View Teams", "➕ Add Team", "🗑️ Remove Team"])

    with t_read:
        section_label("🌍 REGISTERED TEAMS")
        df_t = load_teams()
        st.dataframe(df_t, use_container_width=True, hide_index=True)

    with t_create:
        section_label("➕ ADD NEW TEAM")
        with st.form("create_team", clear_on_submit=True):
            t_name    = st.text_input("Team Name *", placeholder="e.g., Bangladesh")
            t_country = st.text_input("Country", placeholder="e.g., Bangladesh")
            t_rank    = st.number_input("ICC Rank", min_value=1, max_value=20, value=10)
            if st.form_submit_button("➕ Add Team", type="primary"):
                if not t_name.strip():
                    st.error("Team name is required.")
                else:
                    try:
                        conn = get_db_connection()
                        conn.execute("INSERT INTO teams (team_name,country,icc_rank) VALUES (?,?,?)", (t_name.strip(), t_country.strip(), t_rank))
                        conn.commit(); conn.close()
                        st.success(f"✅ Team **{t_name}** added!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error (team may already exist): {e}")

    with t_delete:
        section_label("🗑️ REMOVE TEAM")
        df_td = load_teams()
        if df_td.empty:
            st.info("No teams to remove.")
        else:
            st.markdown("<div class='danger-zone'>", unsafe_allow_html=True)
            del_team  = st.selectbox("Select Team", df_td["team_name"].tolist(), key="del_t")
            st.warning("⚠️ Removing a team will also cascade-delete all associated players and performances.")
            confirm_t = st.checkbox("I understand", key="conf_t")
            if st.button("🗑️ Delete Team", type="primary", disabled=not confirm_t):
                try:
                    t_id = int(df_td[df_td["team_name"] == del_team].iloc[0]["team_id"])
                    conn = get_db_connection()
                    p_ids = [r[0] for r in conn.execute("SELECT player_id FROM players WHERE team_id=?", (t_id,)).fetchall()]
                    for pid in p_ids:
                        conn.execute("DELETE FROM performances WHERE player_id=?", (pid,))
                    conn.execute("DELETE FROM players WHERE team_id=?", (t_id,))
                    conn.execute("DELETE FROM teams WHERE team_id=?", (t_id,))
                    conn.commit(); conn.close()
                    st.success(f"✅ Team **{del_team}** removed.")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error: {e}")
            st.markdown("</div>", unsafe_allow_html=True)


# ═══════════════════════════ MATCHES ═════════════════════════════════════════
with tab_matches:
    m_read, m_create = st.tabs(["📖 View Matches", "➕ Log Match"])

    with m_read:
        section_label("🏟️ MATCH HISTORY")
        df_m = load_matches()
        if df_m.empty:
            st.info("No matches found.")
        else:
            fmt_filter = st.selectbox("Format", ["All"] + sorted(df_m["format"].dropna().unique().tolist()), key="mfmt")
            df_mv = df_m.copy()
            if fmt_filter != "All": df_mv = df_mv[df_mv["format"] == fmt_filter]
            st.markdown(f"<span class='stat-pill'>🏆 {len(df_mv)} match(es)</span>", unsafe_allow_html=True)
            st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
            st.dataframe(df_mv.drop(columns=["match_id"]), use_container_width=True, hide_index=True)

    with m_create:
        section_label("➕ LOG NEW MATCH")
        teams_m    = load_teams()["team_name"].tolist()
        venues_df  = pd.read_sql("SELECT * FROM venues ORDER BY venue_name", get_db_connection())
        venue_map  = dict(zip(venues_df["venue_name"], venues_df["venue_id"]))
        team_ids   = dict(zip(load_teams()["team_name"], load_teams()["team_id"]))
        with st.form("create_match", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                m_desc   = st.text_input("Match Description *", placeholder="e.g., Final Match")
                m_format = st.selectbox("Format *", ["Test","ODI","T20"])
                m_series = st.text_input("Series Name", placeholder="e.g., ICC World Cup 2024")
                m_date   = st.date_input("Match Date")
                m_venue  = st.selectbox("Venue", list(venue_map.keys()))
            with col2:
                m_t1     = st.selectbox("Team 1 *", teams_m, key="m_t1")
                m_t2     = st.selectbox("Team 2 *", teams_m, key="m_t2", index=min(1, len(teams_m)-1))
                m_tossw  = st.selectbox("Toss Winner", teams_m, key="m_tw")
                m_tossd  = st.selectbox("Toss Decision", ["bat first","bowl first"])
                m_winner = st.selectbox("Match Winner", ["No Result"] + teams_m, key="m_win")
                m_margin = st.number_input("Victory Margin", min_value=0, value=0)
                m_vtype  = st.selectbox("Victory Type", ["runs","wickets","tie","no result"])
            if st.form_submit_button("➕ Log Match", type="primary"):
                if m_t1 == m_t2:
                    st.error("⚠️ Team 1 and Team 2 must be different.")
                elif not m_desc.strip():
                    st.error("⚠️ Match description is required.")
                else:
                    try:
                        winner_id = team_ids.get(m_winner) if m_winner != "No Result" else None
                        conn = get_db_connection()
                        conn.execute("""
                            INSERT INTO matches
                              (match_description,format,series_name,match_date,venue_id,
                               team1_id,team2_id,toss_winner_id,toss_decision,
                               winner_team_id,victory_margin,victory_type)
                            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
                        """, (m_desc.strip(), m_format, m_series.strip(), str(m_date),
                              venue_map[m_venue], team_ids[m_t1], team_ids[m_t2],
                              team_ids[m_tossw], m_tossd, winner_id, m_margin, m_vtype))
                        conn.commit(); conn.close()
                        st.success("✅ Match logged successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error: {e}")

fancy_divider()
st.markdown("""
<div style='text-align:center;'>
    <span style='font-size:0.75rem; color:rgba(255,255,255,0.2);'>
        All changes are written directly to <code>cricbuzz.db</code> · Use with caution in production.
    </span>
</div>
""", unsafe_allow_html=True)
