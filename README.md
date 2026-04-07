# 🏏 Cricbuzz LiveStats — Real-Time Cricket Analytics Platform

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.x-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![RapidAPI](https://img.shields.io/badge/RapidAPI-Cricbuzz-0055DA?style=for-the-badge&logo=rapidapi&logoColor=white)

**A production-grade, multi-page cricket analytics dashboard** built with Python and Streamlit.  
Streams live match data from the Cricbuzz API, persists structured records in SQLite, and delivers interactive SQL-driven insights through a premium dark-themed UI.

[📺 Live Demo](#) &nbsp;·&nbsp; [📖 Documentation](#-project-structure) &nbsp;·&nbsp; [🐛 Report a Bug](https://github.com/yourusername/cricbuzz-livestats/issues)

</div>

---

## 📸 Screenshots

| Home Dashboard | Live Matches | ICC Rankings | SQL Analytics |
|---|---|---|---|
| ![Home](https://via.placeholder.com/200x120/0f2027/f7971e?text=Home) | ![Live](https://via.placeholder.com/200x120/141b2d/ff5252?text=Live) | ![Stats](https://via.placeholder.com/200x120/1a2236/ffd200?text=Stats) | ![SQL](https://via.placeholder.com/200x120/0d1117/79c0ff?text=SQL) |

---

## ✨ Features

### 🔴 Live Match Feed
- Real-time scorecards streamed from the Cricbuzz API
- **Auto-refresh every 30 seconds** via `streamlit-autorefresh`
- Filtered to show **only live matches** — completed matches auto-move to the Recent tab
- Format filter pills (Test / ODI / T20)
- Expandable **in-match detailed scorecard** with batting & bowling stats
- Pulsing live indicator with premium match card layout

### 📊 ICC Global Rankings
- Live **player rankings** — Batsmen · Bowlers · All-Rounders
- Supports **Test, ODI, and T20** formats
- Top 3 **KPI leader cards** with player name, country, and rating
- Gold-highlighted **top 3 rows** in the full leaderboard table
- **Plotly interactive bar chart** for ratings distribution
- **CSV export** of any ranking table

### 🔍 SQL Analytics Sandbox
- **25 analytical queries** spanning three complexity tiers:
  - 🟢 **Beginner** (8 queries) — JOINs, filters, GROUP BY
  - 🟡 **Intermediate** (8 queries) — Subqueries, HAVING, aggregations
  - 🔴 **Advanced** (9 queries) — Window functions, CTEs, PIVOT-style aggregations
- Live SQL preview with syntax-highlighted code blocks
- Auto-rendered **Plotly charts** for visual queries
- One-click **CSV export** for any result set

### ⚙️ Data Management (CRUD)
- Full **Create · Read · Update · Delete** operations across:
  - 🏏 **Players** — with team, role, batting/bowling style, nationality, DOB
  - 🌍 **Teams** — with ICC rank and cascade-delete protection
  - 🏟️ **Matches** — with venue, format, toss, winner, and margin
- Form-level input validation
- **Confirmation checkboxes** for destructive operations
- Cascade-delete: removing a team safely removes all linked players & performances

---

## 🧱 System Architecture

```
Cricbuzz/
├── Home.py                       # Application entry point & DB bootstrap
├── cricbuzz.db                   # Local SQLite database (auto-seeded)
├── requirements.txt              # Python dependencies
├── .env                          # API keys (not committed to Git)
│
├── pages/
│   ├── 1_🔴_Live_Matches.py     # Live scorecard feed + auto-refresh
│   ├── 2_📊_Top_Stats.py        # ICC player rankings dashboard
│   ├── 3_🔍_SQL_Queries.py      # Interactive SQL analytics explorer
│   └── 4_⚙️_CRUD_Operations.py  # Database management console
│
└── utils/
    ├── api_client.py             # RapidAPI integration + TTL caching
    ├── db_connection.py          # SQLite connector (absolute path)
    ├── init_db.py                # Schema creation + realistic seed data
    └── ui_styles.py              # Shared design system & component library
```

### Database Schema

```sql
teams        (team_id, team_name, country, icc_rank)
venues       (venue_id, venue_name, city, country, capacity)
players      (player_id, team_id, full_name, playing_role,
              batting_style, bowling_style, dob, nationality)
matches      (match_id, match_description, format, series_name,
              match_date, venue_id, team1_id, team2_id,
              toss_winner_id, toss_decision, winner_team_id,
              victory_margin, victory_type)
performances (performance_id, match_id, player_id, innings,
              batting_position, runs_scored, balls_faced, fours,
              sixes, wickets_taken, overs_bowled, runs_conceded,
              maidens, catches, stumpings)
```

**Indexes:** `idx_perf_player`, `idx_perf_match`, `idx_match_format`, `idx_match_date`, `idx_player_team`

---

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- A free [RapidAPI](https://rapidapi.com) account
- Subscribe to the [Cricbuzz Cricket API](https://rapidapi.com/cricketapilive/api/cricbuzz-cricket)

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/cricbuzz-livestats.git
cd cricbuzz-livestats
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

Create a `.env` file in the project root:

```env
CRICBUZZ_API_KEY=your_rapidapi_key_here
CRICBUZZ_API_HOST=cricbuzz-cricket.p.rapidapi.com
```

> ⚠️ **Never commit your `.env` file.** It is already listed in `.gitignore`.

### 5. Run the Application

```bash
streamlit run Home.py
```

The app will open at `http://localhost:8501`.  
The SQLite database is **auto-created and seeded** with realistic sample data on first launch.

---

## 📦 Dependencies

| Package | Version | Purpose |
|---|---|---|
| `streamlit` | ≥1.32 | Web application framework |
| `pandas` | ≥2.0 | Data manipulation |
| `plotly` | ≥5.0 | Interactive visualizations |
| `requests` | ≥2.31 | REST API calls |
| `python-dotenv` | ≥1.0 | Secure environment variable loading |
| `streamlit-autorefresh` | ≥0.0.1 | Live score auto-refresh |

Install all with:
```bash
pip install -r requirements.txt
```

---

## 🧠 Advanced SQL Queries Implemented

| # | Query | Technique |
|---|---|---|
| Q17 | Player ranking by runs & wickets | `RANK()` Window Function |
| Q18 | Cumulative runs over time | CTE + `SUM() OVER()` |
| Q19 | Bowler economy percentile | `PERCENT_RANK()` Window Function |
| Q20 | Composite power score | Weighted multi-metric aggregation |
| Q21 | Batting consistency analysis | Standard deviation via `SQRT(AVG...)` |
| Q22 | Toss impact analysis | CTE + conditional `CASE` aggregation |
| Q23 | Venue scoring efficiency | Multi-table JOIN aggregation |
| Q24 | Recent form index (last 5) | `ROW_NUMBER() PARTITION BY` |
| Q25 | Multi-format runs comparison | PIVOT-style `CASE WHEN` aggregation |

---

## 🔐 Security

- API keys loaded via **environment variables** — never hardcoded
- All SQL queries use **parameterized statements** to prevent injection
- Cascade deletes include **confirmation checkboxes** to prevent accidental data loss
- `.env` is excluded from version control via `.gitignore`

---

## ⚡ Performance

| Optimization | Implementation |
|---|---|
| API response caching | `@st.cache_data(ttl=30s/300s/3600s)` |
| No redundant API hits | Session state caching for scorecards |
| Live match filtering | Client-side — no extra API call needed |
| DB connection | Absolute path resolution prevents CWD issues |
| SQL indexing | 5 indexes on high-frequency join/filter columns |

---

## 🗺️ Roadmap

- [ ] 🌍 Team rankings dashboard (Men & Women)
- [ ] 🏆 IPL / domestic league points table
- [ ] 📈 Player career trend charts
- [ ] 🔔 Match start notifications
- [ ] 🌙 Light / Dark mode toggle

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Commit your changes: `git commit -m "feat: add your feature"`
4. Push to the branch: `git push origin feature/your-feature-name`
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 👤 Author

**Your Name**  
[![GitHub](https://img.shields.io/badge/GitHub-yourusername-181717?style=flat&logo=github)](https://github.com/yourusername)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-yourprofile-0A66C2?style=flat&logo=linkedin)](https://linkedin.com/in/yourprofile)

---

<div align="center">

Made with ❤️ using Python · Streamlit · SQLite · Plotly

⭐ **Star this repo if you found it useful!**

</div>
