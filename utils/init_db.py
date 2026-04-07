"""
Production-grade database schema initialization with indexes,
constraints, and seed data for the Cricbuzz LiveStats platform.
"""
import sqlite3
import os
import random

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cricbuzz.db')

def initialize_database():
    """Constructs full schema with indexes. Idempotent — safe to run multiple times."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")

    # ── 1. TEAMS ──────────────────────────────────────────────────────────────
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS teams (
        team_id   INTEGER PRIMARY KEY AUTOINCREMENT,
        team_name TEXT    UNIQUE NOT NULL,
        country   TEXT,
        icc_rank  INTEGER
    )''')

    # ── 2. VENUES ─────────────────────────────────────────────────────────────
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS venues (
        venue_id   INTEGER PRIMARY KEY AUTOINCREMENT,
        venue_name TEXT NOT NULL,
        city       TEXT,
        country    TEXT,
        capacity   INTEGER
    )''')

    # ── 3. PLAYERS ────────────────────────────────────────────────────────────
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS players (
        player_id     INTEGER PRIMARY KEY AUTOINCREMENT,
        team_id       INTEGER,
        full_name     TEXT    NOT NULL,
        playing_role  TEXT,
        batting_style TEXT,
        bowling_style TEXT,
        dob           TEXT,
        nationality   TEXT,
        FOREIGN KEY (team_id) REFERENCES teams(team_id)
    )''')

    # ── 4. MATCHES ────────────────────────────────────────────────────────────
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS matches (
        match_id          INTEGER PRIMARY KEY AUTOINCREMENT,
        match_description TEXT,
        format            TEXT    CHECK(format IN ('Test','ODI','T20','Other')),
        series_name       TEXT,
        match_date        TEXT,
        venue_id          INTEGER,
        team1_id          INTEGER,
        team2_id          INTEGER,
        toss_winner_id    INTEGER,
        toss_decision     TEXT    CHECK(toss_decision IN ('bat first','bowl first')),
        winner_team_id    INTEGER,
        victory_margin    INTEGER,
        victory_type      TEXT    CHECK(victory_type IN ('runs','wickets','tie','no result',NULL)),
        FOREIGN KEY (venue_id)       REFERENCES venues(venue_id),
        FOREIGN KEY (team1_id)       REFERENCES teams(team_id),
        FOREIGN KEY (team2_id)       REFERENCES teams(team_id),
        FOREIGN KEY (toss_winner_id) REFERENCES teams(team_id),
        FOREIGN KEY (winner_team_id) REFERENCES teams(team_id)
    )''')

    # ── 5. PERFORMANCES ───────────────────────────────────────────────────────
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS performances (
        performance_id   INTEGER PRIMARY KEY AUTOINCREMENT,
        match_id         INTEGER NOT NULL,
        player_id        INTEGER NOT NULL,
        innings          INTEGER DEFAULT 1,
        batting_position INTEGER,
        runs_scored      INTEGER DEFAULT 0,
        balls_faced      INTEGER DEFAULT 0,
        fours            INTEGER DEFAULT 0,
        sixes            INTEGER DEFAULT 0,
        is_out           INTEGER DEFAULT 1,
        wickets_taken    INTEGER DEFAULT 0,
        overs_bowled     REAL    DEFAULT 0.0,
        runs_conceded    INTEGER DEFAULT 0,
        maidens          INTEGER DEFAULT 0,
        catches          INTEGER DEFAULT 0,
        stumpings        INTEGER DEFAULT 0,
        FOREIGN KEY (match_id)  REFERENCES matches(match_id),
        FOREIGN KEY (player_id) REFERENCES players(player_id)
    )''')

    # ── PERFORMANCE INDEXES ───────────────────────────────────────────────────
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_perf_player  ON performances(player_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_perf_match   ON performances(match_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_match_format ON matches(format)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_match_date   ON matches(match_date)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_player_team  ON players(team_id)")

    conn.commit()
    conn.close()
    print("✅ Schema initialized with indexes.")

def seed_database():
    """Seeds the database with realistic cricket data if tables are empty."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Skip if data already exists
    cursor.execute("SELECT COUNT(*) FROM teams")
    if cursor.fetchone()[0] > 0:
        conn.close()
        print("ℹ️  Database already seeded. Skipping.")
        return

    # Teams
    teams = [
        ('India', 'India', 1),
        ('Australia', 'Australia', 2),
        ('England', 'England', 3),
        ('South Africa', 'South Africa', 4),
        ('New Zealand', 'New Zealand', 5),
        ('Pakistan', 'Pakistan', 6),
        ('West Indies', 'West Indies', 7),
        ('Sri Lanka', 'Sri Lanka', 8),
    ]
    cursor.executemany("INSERT INTO teams (team_name, country, icc_rank) VALUES (?, ?, ?)", teams)

    # Venues
    venues = [
        ('Wankhede Stadium', 'Mumbai', 'India', 33000),
        ('Melbourne Cricket Ground', 'Melbourne', 'Australia', 100024),
        ("Lord's Cricket Ground", 'London', 'England', 31100),
        ('Eden Gardens', 'Kolkata', 'India', 66000),
        ('Sydney Cricket Ground', 'Sydney', 'Australia', 48000),
        ('Newlands Cricket Ground', 'Cape Town', 'South Africa', 25000),
        ('SuperSport Park', 'Centurion', 'South Africa', 22000),
        ('Headingley', 'Leeds', 'England', 20000),
    ]
    cursor.executemany("INSERT INTO venues (venue_name, city, country, capacity) VALUES (?, ?, ?, ?)", venues)

    # Players (team_id, full_name, role, batting, bowling, dob, nationality)
    players = [
        (1, 'Virat Kohli',      'Top-Order Batsman',   'Right-Handed', 'Right-arm medium',   '1988-11-05', 'Indian'),
        (1, 'Rohit Sharma',     'Top-Order Batsman',   'Right-Handed', 'Right-arm medium',   '1987-04-30', 'Indian'),
        (1, 'Jasprit Bumrah',   'Pace Bowler',         'Right-Handed', 'Right-arm fast',     '1993-12-06', 'Indian'),
        (1, 'Ravindra Jadeja',  'All-Rounder',         'Left-Handed',  'Left-arm orthodox',  '1988-12-06', 'Indian'),
        (1, 'MS Dhoni',         'Wicket-Keeper',       'Right-Handed', 'Right-arm medium',   '1981-07-07', 'Indian'),
        (1, 'Shubman Gill',     'Top-Order Batsman',   'Right-Handed', 'Right-arm medium',   '1999-09-08', 'Indian'),
        (2, 'Pat Cummins',      'Pace Bowler',         'Right-Handed', 'Right-arm fast',     '1993-05-08', 'Australian'),
        (2, 'Glenn Maxwell',    'All-Rounder',         'Right-Handed', 'Right-arm offbreak', '1988-10-14', 'Australian'),
        (2, 'David Warner',     'Top-Order Batsman',   'Left-Handed',  'Right-arm medium',   '1986-10-27', 'Australian'),
        (2, 'Mitchell Starc',   'Pace Bowler',         'Left-Handed',  'Left-arm fast',      '1990-01-30', 'Australian'),
        (3, 'Joe Root',         'Top-Order Batsman',   'Right-Handed', 'Right-arm offbreak', '1990-12-30', 'English'),
        (3, 'Jofra Archer',     'Pace Bowler',         'Right-Handed', 'Right-arm fast',     '1995-04-01', 'English'),
        (3, 'Ben Stokes',       'All-Rounder',         'Left-Handed',  'Right-arm fast',     '1991-06-04', 'English'),
        (4, 'Kagiso Rabada',    'Pace Bowler',         'Right-Handed', 'Right-arm fast',     '1995-05-25', 'South African'),
        (4, 'Quinton de Kock',  'Wicket-Keeper',       'Left-Handed',  'Right-arm medium',   '1992-12-17', 'South African'),
        (5, 'Kane Williamson',  'Top-Order Batsman',   'Right-Handed', 'Right-arm offbreak', '1990-08-08', 'New Zealander'),
        (5, 'Trent Boult',      'Pace Bowler',         'Right-Handed', 'Left-arm fast',      '1989-07-22', 'New Zealander'),
        (6, 'Babar Azam',       'Top-Order Batsman',   'Right-Handed', 'Right-arm medium',   '1994-10-15', 'Pakistani'),
        (6, 'Shaheen Afridi',   'Pace Bowler',         'Left-Handed',  'Left-arm fast',      '2000-04-06', 'Pakistani'),
    ]
    cursor.executemany(
        "INSERT INTO players (team_id, full_name, playing_role, batting_style, bowling_style, dob, nationality) VALUES (?, ?, ?, ?, ?, ?, ?)",
        players
    )

    # Matches
    matches_data = [
        ('ODI World Cup Final',   'ODI',  'ICC ODI World Cup 2023',      '2023-11-19', 2, 1, 2, 2, 'bowl first', 2,  6,  'wickets'),
        ('T20 WC Semi-Final 1',   'T20',  'ICC T20 World Cup 2022',      '2022-11-10', 1, 1, 3, 3, 'bat first',  3,  10, 'wickets'),
        ('BGT Test 1',            'Test', 'Border-Gavaskar Trophy 2024', '2024-01-15', 2, 1, 2, 1, 'bat first',  1,  45, 'runs'),
        ('BGT Test 2',            'Test', 'Border-Gavaskar Trophy 2024', '2024-01-25', 5, 2, 1, 2, 'bowl first', 1,  8,  'wickets'),
        ('SA T20 vs IND Game 1',  'T20',  'India tour of SA 2024',       '2024-12-10', 6, 1, 4, 1, 'bat first',  4,  12, 'runs'),
        ('ENG vs NZ ODI 2',       'ODI',  'NZ tour of England 2023',     '2023-09-18', 3, 3, 5, 5, 'bowl first', 3,  3,  'wickets'),
        ('PAK vs AUS Test 1',     'Test', 'Pakistan vs Australia 2024',  '2024-03-07', 1, 6, 2, 6, 'bat first',  2,  7,  'wickets'),
        ('WI vs IND T20 Series',  'T20',  'India tour of WI 2023',       '2023-08-01', 4, 7, 1, 1, 'bowl first', 1,  14, 'runs'),
        ('SL vs ENG ODI 3',       'ODI',  'England tour of SL 2024',     '2024-02-02', 3, 8, 3, 8, 'bat first',  3,  55, 'runs'),
        ('IND vs PAK WT20',       'T20',  'ICC T20 World Cup 2024',      '2024-06-09', 9, 1, 6, 1, 'bowl first', 1,  6,  'runs'),
    ]
    cursor.executemany("""
        INSERT INTO matches
          (match_description, format, series_name, match_date, venue_id,
           team1_id, team2_id, toss_winner_id, toss_decision,
           winner_team_id, victory_margin, victory_type)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, matches_data)

    # Performances — realistic simulation
    random.seed(42)
    bowler_pids  = {3, 7, 10, 12, 14, 17, 19}   # Bowlers by insert order (1-indexed)
    keeper_pids  = {5, 15}
    ar_pids      = {4, 8, 13}

    for m_id in range(1, 11):
        for p_id in range(1, 20):
            is_bowler = p_id in bowler_pids
            is_ar     = p_id in ar_pids
            runs      = random.randint(0, 15)  if is_bowler else random.randint(10, 145)
            balls     = max(1, runs + random.randint(-10, 25))
            fours     = runs // 10
            sixes     = runs // 25
            wickets   = random.randint(1, 5) if (is_bowler or is_ar) else 0
            overs     = round(random.uniform(3, 10), 1) if (is_bowler or is_ar) else 0.0
            r_con     = int(overs * random.uniform(5, 9)) if overs > 0 else 0
            catches   = random.randint(0, 2)
            stumps    = random.randint(0, 1) if p_id in keeper_pids else 0
            cursor.execute("""
                INSERT INTO performances
                  (match_id, player_id, runs_scored, balls_faced, fours, sixes,
                   wickets_taken, overs_bowled, runs_conceded, catches, stumpings)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (m_id, p_id, runs, balls, fours, sixes, wickets, overs, r_con, catches, stumps))

    conn.commit()
    conn.close()
    print("✅ Database seeded with realistic cricket data.")

if __name__ == '__main__':
    initialize_database()
    seed_database()
