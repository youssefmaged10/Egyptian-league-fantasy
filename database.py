import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "fantasy_epl_2026_27.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS clubs (
            id TEXT PRIMARY KEY,
            fotmob_id INTEGER NOT NULL,
            name_en TEXT NOT NULL,
            name_ar TEXT NOT NULL,
            short_en TEXT NOT NULL,
            city_en TEXT NOT NULL,
            city_ar TEXT NOT NULL,
            stadium_en TEXT NOT NULL,
            stadium_ar TEXT NOT NULL,
            primary_color TEXT NOT NULL,
            secondary_color TEXT NOT NULL,
            accent_color TEXT NOT NULL,
            text_on_primary TEXT NOT NULL,
            kit_manufacturer TEXT NOT NULL,
            kit_pattern TEXT NOT NULL,
            kit_description TEXT NOT NULL,
            gk_primary TEXT NOT NULL,
            gk_secondary TEXT NOT NULL,
            logo_remote_url TEXT NOT NULL,
            logo_local_path TEXT NOT NULL,
            home_kit_path TEXT NOT NULL,
            gk_kit_path TEXT NOT NULL,
            played INTEGER DEFAULT 11,
            won INTEGER DEFAULT 0,
            drawn INTEGER DEFAULT 0,
            lost INTEGER DEFAULT 0,
            gf INTEGER DEFAULT 0,
            ga INTEGER DEFAULT 0,
            pts INTEGER DEFAULT 0,
            fdr_rating INTEGER DEFAULT 3
        );

        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slug TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            short_name TEXT NOT NULL,
            club_id TEXT NOT NULL REFERENCES clubs(id),
            position TEXT NOT NULL CHECK(position IN ('GKP','DEF','MID','FWD')),
            price REAL NOT NULL,
            form REAL NOT NULL,
            total_points INTEGER NOT NULL DEFAULT 0,
            gw_points INTEGER NOT NULL DEFAULT 0,
            ownership REAL NOT NULL DEFAULT 1.5,
            minutes INTEGER NOT NULL DEFAULT 0,
            goals INTEGER NOT NULL DEFAULT 0,
            assists INTEGER NOT NULL DEFAULT 0,
            clean_sheets INTEGER NOT NULL DEFAULT 0,
            saves INTEGER NOT NULL DEFAULT 0,
            bonus INTEGER NOT NULL DEFAULT 0,
            yellow_cards INTEGER NOT NULL DEFAULT 0,
            shirt_number INTEGER NOT NULL DEFAULT 10,
            status TEXT NOT NULL DEFAULT 'AVAILABLE'
        );

        CREATE TABLE IF NOT EXISTS fixtures (
            id TEXT PRIMARY KEY,
            round INTEGER NOT NULL,
            kickoff TEXT NOT NULL,
            home_id TEXT NOT NULL REFERENCES clubs(id),
            away_id TEXT NOT NULL REFERENCES clubs(id),
            status TEXT NOT NULL CHECK(status IN ('FT','LIVE','UPCOMING')),
            home_score INTEGER,
            away_score INTEGER,
            venue_en TEXT NOT NULL,
            venue_ar TEXT NOT NULL,
            broadcaster TEXT NOT NULL,
            featured INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS player_gw_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL REFERENCES players(id) ON DELETE CASCADE,
            gw INTEGER NOT NULL,
            opponent_short TEXT NOT NULL,
            is_home INTEGER NOT NULL DEFAULT 1,
            minutes INTEGER NOT NULL DEFAULT 0,
            goals INTEGER NOT NULL DEFAULT 0,
            assists INTEGER NOT NULL DEFAULT 0,
            clean_sheet INTEGER NOT NULL DEFAULT 0,
            goals_conceded INTEGER NOT NULL DEFAULT 0,
            saves INTEGER NOT NULL DEFAULT 0,
            yellow_cards INTEGER NOT NULL DEFAULT 0,
            bonus INTEGER NOT NULL DEFAULT 0,
            points INTEGER NOT NULL DEFAULT 0,
            UNIQUE(player_id, gw)
        );

        CREATE TABLE IF NOT EXISTS gameweek_state (
            gw INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('FINISHED','LIVE','OPEN','UPCOMING')),
            deadline TEXT NOT NULL,
            average_pts INTEGER NOT NULL DEFAULT 0,
            highest_pts INTEGER NOT NULL DEFAULT 0,
            is_current INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS managers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            password_hash TEXT,
            team_name TEXT NOT NULL,
            manager_name TEXT NOT NULL,
            favorite_club_id TEXT REFERENCES clubs(id),
            bank REAL NOT NULL DEFAULT 1.5,
            free_transfers INTEGER NOT NULL DEFAULT 2,
            total_points INTEGER NOT NULL DEFAULT 742,
            gw_points INTEGER NOT NULL DEFAULT 78,
            overall_rank INTEGER NOT NULL DEFAULT 1842,
            formation TEXT NOT NULL DEFAULT '3-4-3',
            active_chip TEXT DEFAULT NULL,
            created_at TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            manager_id INTEGER NOT NULL REFERENCES managers(id) ON DELETE CASCADE,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS squad_picks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            manager_id INTEGER NOT NULL REFERENCES managers(id) ON DELETE CASCADE,
            player_id INTEGER NOT NULL REFERENCES players(id) ON DELETE CASCADE,
            slot_index INTEGER NOT NULL,
            is_starter INTEGER NOT NULL DEFAULT 1,
            bench_order INTEGER NOT NULL DEFAULT 0,
            is_captain INTEGER NOT NULL DEFAULT 0,
            is_vice INTEGER NOT NULL DEFAULT 0,
            UNIQUE(manager_id, player_id)
        );

        CREATE TABLE IF NOT EXISTS chips_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            manager_id INTEGER NOT NULL REFERENCES managers(id) ON DELETE CASCADE,
            chip_key TEXT NOT NULL CHECK(chip_key IN ('wildcard','free_hit','bench_boost','triple_captain')),
            chip_name TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('AVAILABLE','ACTIVE','USED')) DEFAULT 'AVAILABLE',
            used_gw INTEGER DEFAULT NULL,
            UNIQUE(manager_id, chip_key)
        );

        CREATE TABLE IF NOT EXISTS transfers_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            manager_id INTEGER NOT NULL REFERENCES managers(id) ON DELETE CASCADE,
            gw INTEGER NOT NULL,
            player_out_id INTEGER NOT NULL REFERENCES players(id),
            player_in_id INTEGER NOT NULL REFERENCES players(id),
            cost_pts INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS leagues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            league_type TEXT NOT NULL CHECK(league_type IN ('CLASSIC','H2H','GLOBAL')),
            invite_code TEXT UNIQUE NOT NULL,
            created_by INTEGER REFERENCES managers(id)
        );

        CREATE TABLE IF NOT EXISTS league_members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            league_id INTEGER NOT NULL REFERENCES leagues(id) ON DELETE CASCADE,
            manager_id INTEGER REFERENCES managers(id),
            team_name TEXT NOT NULL,
            manager_name TEXT NOT NULL,
            gw_points INTEGER NOT NULL DEFAULT 0,
            total_points INTEGER NOT NULL DEFAULT 0,
            prev_rank INTEGER NOT NULL DEFAULT 1,
            is_user INTEGER NOT NULL DEFAULT 0
        );
        """
    )

    # Safe schema migrations for existing SQLite files
    cols = {r["name"] for r in cur.execute("PRAGMA table_info(managers)").fetchall()}
    if "email" not in cols:
        cur.execute("ALTER TABLE managers ADD COLUMN email TEXT")
    if "password_hash" not in cols:
        cur.execute("ALTER TABLE managers ADD COLUMN password_hash TEXT")
    if "created_at" not in cols:
        cur.execute("ALTER TABLE managers ADD COLUMN created_at TEXT DEFAULT ''")
    cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_managers_email ON managers(email)")

    conn.commit()
    conn.close()
