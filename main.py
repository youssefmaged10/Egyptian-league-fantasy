from datetime import datetime, timezone
from pathlib import Path
import random
import string
from typing import List, Optional, Dict, Any

from fastapi import FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.auth import create_session, hash_password, resolve_session_manager, verify_password
from backend.database import get_connection
from backend.seed import provision_new_manager, seed_database

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="Nile Fantasy — Egyptian Premier League 2026/27 API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    seed_database(force=False)


# ---------------------------------------------------------------------------
# Pydantic Schemas
# ---------------------------------------------------------------------------
class SquadPickUpdate(BaseModel):
    player_id: int
    slot_index: int
    is_starter: bool
    bench_order: int = 0
    is_captain: bool = False
    is_vice: bool = False


class SaveSquadRequest(BaseModel):
    formation: str
    picks: List[SquadPickUpdate]


class ChipRequest(BaseModel):
    chip_key: str
    action: str = "toggle"  # "activate" | "deactivate" | "toggle"


class TransferPair(BaseModel):
    out_player_id: int
    in_player_id: int


class ConfirmTransfersRequest(BaseModel):
    transfers: List[TransferPair]


class CreateLeagueRequest(BaseModel):
    name: str
    league_type: str = "CLASSIC"


class JoinLeagueRequest(BaseModel):
    invite_code: str


class RegisterRequest(BaseModel):
    manager_name: str
    email: str
    password: str
    team_name: str
    favorite_club_id: str = "alahly"
    invite_code: Optional[str] = None


class LoginRequest(BaseModel):
    email: str
    password: str
    invite_code: Optional[str] = None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _row_to_dict(row) -> Dict[str, Any]:
    return dict(row) if row is not None else {}


def _get_current_gw(conn) -> int:
    row = conn.execute("SELECT gw FROM gameweek_state WHERE is_current = 1").fetchone()
    return int(row["gw"]) if row else 12


def _enrich_players(conn, gw_next: int = 12) -> List[Dict[str, Any]]:
    clubs = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM clubs").fetchall()}
    fixtures = conn.execute("SELECT * FROM fixtures WHERE round = ?", (gw_next,)).fetchall()
    next_fx_by_club: Dict[str, Dict[str, Any]] = {}
    for f in fixtures:
        hc = clubs[f["home_id"]]
        ac = clubs[f["away_id"]]
        next_fx_by_club[f["home_id"]] = {
            "opponent_short": ac["short_en"],
            "opponent_name": ac["name_en"],
            "is_home": True,
            "label": f"vs {ac['short_en']} (H)",
            "fdr": ac["fdr_rating"],
            "kickoff": f["kickoff"],
        }
        next_fx_by_club[f["away_id"]] = {
            "opponent_short": hc["short_en"],
            "opponent_name": hc["name_en"],
            "is_home": False,
            "label": f"@ {hc['short_en']} (A)",
            "fdr": min(5, hc["fdr_rating"] + (1 if hc["fdr_rating"] < 5 else 0)),
            "kickoff": f["kickoff"],
        }

    players = conn.execute("SELECT * FROM players ORDER BY total_points DESC, price DESC").fetchall()
    result = []
    for p in players:
        d = dict(p)
        club = clubs[d["club_id"]]
        d["club_name"] = club["name_en"]
        d["club_name_ar"] = club["name_ar"]
        d["club_short"] = club["short_en"]
        d["club_primary"] = club["primary_color"]
        d["club_secondary"] = club["secondary_color"]
        d["logo_url"] = club["logo_remote_url"]
        d["logo_local"] = club["logo_local_path"]
        d["kit_path"] = club["gk_kit_path"] if d["position"] == "GKP" else club["home_kit_path"]
        d["next_fixture"] = next_fx_by_club.get(
            d["club_id"],
            {"opponent_short": "BYE", "opponent_name": "Bye", "is_home": True, "label": "BYE", "fdr": 2, "kickoff": ""},
        )
        result.append(d)
    return result


def _safe_manager_dict(row) -> Dict[str, Any]:
    d = dict(row) if row is not None else {}
    d.pop("password_hash", None)
    return d


def _join_league_by_code(conn, manager_id: int, raw_code: str) -> Optional[Dict[str, Any]]:
    code = raw_code.strip().upper()
    if not code:
        return None
    league = conn.execute("SELECT * FROM leagues WHERE UPPER(invite_code) = ?", (code,)).fetchone()
    if not league:
        return None
    exists = conn.execute(
        "SELECT id FROM league_members WHERE league_id = ? AND manager_id = ?",
        (league["id"], manager_id),
    ).fetchone()
    if not exists:
        mgr = conn.execute("SELECT * FROM managers WHERE id = ?", (manager_id,)).fetchone()
        conn.execute(
            "INSERT INTO league_members (league_id, manager_id, team_name, manager_name, gw_points, total_points, prev_rank, is_user) VALUES (?,?,?,?,?,?,?,?)",
            (league["id"], manager_id, mgr["team_name"], mgr["manager_name"], mgr["gw_points"], mgr["total_points"], 1, 0),
        )
    return dict(league)


def _sync_manager_league_points(conn, manager_id: int) -> None:
    mgr = conn.execute("SELECT team_name, manager_name, gw_points, total_points FROM managers WHERE id = ?", (manager_id,)).fetchone()
    if not mgr:
        return
    conn.execute(
        "UPDATE league_members SET team_name = ?, manager_name = ?, gw_points = ?, total_points = ? WHERE manager_id = ?",
        (mgr["team_name"], mgr["manager_name"], mgr["gw_points"], mgr["total_points"], manager_id),
    )


def _get_squad_payload(conn, manager_id: int) -> Dict[str, Any]:
    mgr = conn.execute("SELECT * FROM managers WHERE id = ?", (manager_id,)).fetchone()
    if not mgr:
        raise HTTPException(status_code=404, detail="Manager not found")
    mgr_dict = _safe_manager_dict(mgr)
    current_gw = _get_current_gw(conn)

    all_players = {p["id"]: p for p in _enrich_players(conn, current_gw)}
    picks_rows = conn.execute(
        "SELECT * FROM squad_picks WHERE manager_id = ? ORDER BY is_starter DESC, slot_index ASC",
        (manager_id,),
    ).fetchall()

    picks = []
    squad_value = 0.0
    for row in picks_rows:
        p = all_players[row["player_id"]]
        squad_value += p["price"]
        picks.append(
            {
                **dict(row),
                "is_starter": bool(row["is_starter"]),
                "is_captain": bool(row["is_captain"]),
                "is_vice": bool(row["is_vice"]),
                "player": p,
            }
        )

    chips = [
        dict(c)
        for c in conn.execute("SELECT * FROM chips_usage WHERE manager_id = ? ORDER BY id ASC", (manager_id,)).fetchall()
    ]

    mgr_dict["squad_value"] = round(squad_value, 1)
    mgr_dict["total_budget"] = round(squad_value + mgr_dict["bank"], 1)

    return {
        "manager": mgr_dict,
        "current_gw": current_gw,
        "picks": picks,
        "chips": chips,
    }


# ---------------------------------------------------------------------------
# API Endpoints
# ---------------------------------------------------------------------------
@app.get("/api/health")
def health() -> Dict[str, Any]:
    return {"status": "ok", "season": "2026/27", "league": "Egyptian Premier League"}


@app.get("/api/public/clubs")
def public_clubs() -> Dict[str, Any]:
    conn = get_connection()
    try:
        clubs = [dict(c) for c in conn.execute("SELECT id, name_en, name_ar, short_en, logo_remote_url, logo_local_path, home_kit_path FROM clubs ORDER BY pts DESC").fetchall()]
        return {"clubs": clubs}
    finally:
        conn.close()


@app.get("/api/leagues/preview/{invite_code}")
def preview_league(invite_code: str) -> Dict[str, Any]:
    conn = get_connection()
    try:
        code = invite_code.strip().upper()
        league = conn.execute("SELECT * FROM leagues WHERE UPPER(invite_code) = ?", (code,)).fetchone()
        if not league:
            raise HTTPException(status_code=404, detail=f"Invite code '{code}' not found.")
        count = conn.execute("SELECT COUNT(*) FROM league_members WHERE league_id = ?", (league["id"],)).fetchone()[0]
        return {
            "id": league["id"],
            "name": league["name"],
            "league_type": league["league_type"],
            "invite_code": league["invite_code"],
            "member_count": count,
        }
    finally:
        conn.close()


@app.post("/api/auth/register")
def register(req: RegisterRequest) -> Dict[str, Any]:
    conn = get_connection()
    try:
        email = req.email.strip().lower()
        manager_name = req.manager_name.strip()
        team_name = req.team_name.strip()
        if len(manager_name) < 2:
            raise HTTPException(status_code=400, detail="Manager name must be at least 2 characters.")
        if "@" not in email or "." not in email:
            raise HTTPException(status_code=400, detail="Please enter a valid email address.")
        if len(req.password) < 6:
            raise HTTPException(status_code=400, detail="Password must be at least 6 characters.")
        if len(team_name) < 3:
            raise HTTPException(status_code=400, detail="Fantasy team name must be at least 3 characters.")

        existing = conn.execute("SELECT id FROM managers WHERE LOWER(email) = ?", (email,)).fetchone()
        if existing:
            raise HTTPException(status_code=400, detail="An account with this email already exists.")

        club_ok = conn.execute("SELECT id FROM clubs WHERE id = ?", (req.favorite_club_id,)).fetchone()
        fav_club = req.favorite_club_id if club_ok else "alahly"
        now_iso = datetime.now(timezone.utc).isoformat()

        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO managers (
                email, password_hash, team_name, manager_name, favorite_club_id,
                bank, free_transfers, total_points, gw_points, overall_rank, formation, created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                email,
                hash_password(req.password),
                team_name,
                manager_name,
                fav_club,
                1.5,
                2,
                0,
                0,
                2450,
                "3-4-3",
                now_iso,
            ),
        )
        new_id = cur.lastrowid
        provision_new_manager(conn, new_id, fav_club)

        joined_league = None
        if req.invite_code:
            joined_league = _join_league_by_code(conn, new_id, req.invite_code)

        token = create_session(conn, new_id)
        conn.commit()

        mgr = _safe_manager_dict(conn.execute("SELECT * FROM managers WHERE id = ?", (new_id,)).fetchone())
        return {
            "ok": True,
            "token": token,
            "manager": mgr,
            "joined_league": joined_league,
        }
    finally:
        conn.close()


@app.post("/api/auth/login")
def login(req: LoginRequest) -> Dict[str, Any]:
    conn = get_connection()
    try:
        email = req.email.strip().lower()
        row = conn.execute("SELECT * FROM managers WHERE LOWER(email) = ?", (email,)).fetchone()
        if not row or not verify_password(req.password, row["password_hash"]):
            raise HTTPException(status_code=401, detail="Invalid email or password.")

        joined_league = None
        if req.invite_code:
            joined_league = _join_league_by_code(conn, row["id"], req.invite_code)

        token = create_session(conn, row["id"])
        conn.commit()
        return {
            "ok": True,
            "token": token,
            "manager": _safe_manager_dict(row),
            "joined_league": joined_league,
        }
    finally:
        conn.close()


@app.post("/api/auth/logout")
def logout(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    conn = get_connection()
    try:
        token = authorization.replace("Bearer ", "").strip() if authorization else ""
        if token:
            conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
            conn.commit()
        return {"ok": True}
    finally:
        conn.close()


@app.get("/api/auth/me")
def auth_me(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    conn = get_connection()
    try:
        token = authorization.replace("Bearer ", "").strip() if authorization else ""
        mid = resolve_session_manager(conn, token)
        if not mid:
            raise HTTPException(status_code=401, detail="Not authenticated")
        row = conn.execute("SELECT * FROM managers WHERE id = ?", (mid,)).fetchone()
        if not row:
            raise HTTPException(status_code=401, detail="Session expired")
        return {"manager": _safe_manager_dict(row)}
    finally:
        conn.close()


@app.get("/api/bootstrap")
def bootstrap(manager_id: int = 1) -> Dict[str, Any]:
    conn = get_connection()
    try:
        current_gw = _get_current_gw(conn)
        clubs = [dict(c) for c in conn.execute("SELECT * FROM clubs ORDER BY pts DESC, (gf - ga) DESC").fetchall()]
        players = _enrich_players(conn, current_gw)
        gameweeks = [dict(g) for g in conn.execute("SELECT * FROM gameweek_state ORDER BY gw ASC").fetchall()]
        squad = _get_squad_payload(conn, manager_id)
        return {
            "season": {
                "name": "Egyptian Premier League 2026/27",
                "name_ar": "الدوري المصري الممتاز 2026–2027",
                "sponsor": "ORA League • Season 68",
                "current_gw": current_gw,
            },
            "gameweeks": gameweeks,
            "clubs": clubs,
            "players": players,
            **squad,
        }
    finally:
        conn.close()


@app.get("/api/squad/{manager_id}")
def get_squad(manager_id: int) -> Dict[str, Any]:
    conn = get_connection()
    try:
        return _get_squad_payload(conn, manager_id)
    finally:
        conn.close()


@app.post("/api/squad/{manager_id}/save")
def save_squad(manager_id: int, req: SaveSquadRequest) -> Dict[str, Any]:
    conn = get_connection()
    try:
        if len(req.picks) != 15:
            raise HTTPException(status_code=400, detail="Squad must contain exactly 15 players.")

        existing_ids = {
            r["player_id"]
            for r in conn.execute("SELECT player_id FROM squad_picks WHERE manager_id = ?", (manager_id,)).fetchall()
        }
        incoming_ids = {p.player_id for p in req.picks}
        if existing_ids != incoming_ids:
            raise HTTPException(status_code=400, detail="Submitted picks do not match your current 15-man squad.")

        starters = [p for p in req.picks if p.is_starter]
        bench = [p for p in req.picks if not p.is_starter]
        if len(starters) != 11 or len(bench) != 4:
            raise HTTPException(status_code=400, detail="Must select 11 starters and 4 substitutes.")

        # Validate formation counts
        pos_map = {
            r["id"]: r["position"]
            for r in conn.execute(
                f"SELECT id, position FROM players WHERE id IN ({','.join('?' for _ in incoming_ids)})",
                tuple(incoming_ids),
            ).fetchall()
        }

        counts = {"GKP": 0, "DEF": 0, "MID": 0, "FWD": 0}
        for p in starters:
            counts[pos_map[p.player_id]] += 1

        if counts["GKP"] != 1 or counts["DEF"] < 3 or counts["MID"] < 2 or counts["FWD"] < 1:
            raise HTTPException(
                status_code=400,
                detail="Invalid formation: need 1 GKP, at least 3 DEF, at least 2 MID, and at least 1 FWD.",
            )

        caps = [p for p in starters if p.is_captain]
        vices = [p for p in starters if p.is_vice]
        if len(caps) != 1 or len(vices) != 1 or caps[0].player_id == vices[0].player_id:
            raise HTTPException(status_code=400, detail="Select 1 Captain and 1 distinct Vice-Captain in the Starting XI.")

        formation_str = f"{counts['DEF']}-{counts['MID']}-{counts['FWD']}"
        conn.execute("UPDATE managers SET formation = ? WHERE id = ?", (formation_str, manager_id))

        for p in req.picks:
            conn.execute(
                """
                UPDATE squad_picks
                SET slot_index = ?, is_starter = ?, bench_order = ?, is_captain = ?, is_vice = ?
                WHERE manager_id = ? AND player_id = ?
                """,
                (
                    p.slot_index,
                    1 if p.is_starter else 0,
                    p.bench_order,
                    1 if p.is_captain else 0,
                    1 if p.is_vice else 0,
                    manager_id,
                    p.player_id,
                ),
            )
        conn.commit()
        return {"ok": True, "formation": formation_str, **_get_squad_payload(conn, manager_id)}
    finally:
        conn.close()


@app.post("/api/squad/{manager_id}/chip")
def toggle_chip(manager_id: int, req: ChipRequest) -> Dict[str, Any]:
    conn = get_connection()
    try:
        current_gw = _get_current_gw(conn)
        chip = conn.execute(
            "SELECT * FROM chips_usage WHERE manager_id = ? AND chip_key = ?",
            (manager_id, req.chip_key),
        ).fetchone()
        if not chip:
            raise HTTPException(status_code=404, detail="Chip not found")
        if chip["status"] == "USED":
            raise HTTPException(status_code=400, detail=f"{chip['chip_name']} was already used in GW{chip['used_gw']}.")

        # Only one chip active at a time
        if chip["status"] == "ACTIVE":
            conn.execute(
                "UPDATE chips_usage SET status = 'AVAILABLE', used_gw = NULL WHERE manager_id = ? AND chip_key = ?",
                (manager_id, req.chip_key),
            )
            conn.execute("UPDATE managers SET active_chip = NULL WHERE id = ?", (manager_id,))
        else:
            conn.execute(
                "UPDATE chips_usage SET status = 'AVAILABLE', used_gw = NULL WHERE manager_id = ? AND status = 'ACTIVE'",
                (manager_id,),
            )
            conn.execute(
                "UPDATE chips_usage SET status = 'ACTIVE', used_gw = ? WHERE manager_id = ? AND chip_key = ?",
                (current_gw, manager_id, req.chip_key),
            )
            conn.execute("UPDATE managers SET active_chip = ? WHERE id = ?", (req.chip_key, manager_id))
            if req.chip_key in ("wildcard", "free_hit"):
                conn.execute("UPDATE managers SET free_transfers = 99 WHERE id = ?", (manager_id,))

        conn.commit()
        return {"ok": True, **_get_squad_payload(conn, manager_id)}
    finally:
        conn.close()


@app.post("/api/transfers/{manager_id}")
def confirm_transfers(manager_id: int, req: ConfirmTransfersRequest) -> Dict[str, Any]:
    conn = get_connection()
    try:
        if not req.transfers:
            raise HTTPException(status_code=400, detail="No transfers provided.")

        mgr = dict(conn.execute("SELECT * FROM managers WHERE id = ?", (manager_id,)).fetchone())
        current_gw = _get_current_gw(conn)
        picks = [
            dict(r)
            for r in conn.execute("SELECT * FROM squad_picks WHERE manager_id = ?", (manager_id,)).fetchall()
        ]
        pick_by_pid = {p["player_id"]: p for p in picks}
        all_players = {p["id"]: dict(p) for p in conn.execute("SELECT * FROM players").fetchall()}

        new_squad_ids = set(pick_by_pid.keys())
        bank = mgr["bank"]

        for t in req.transfers:
            if t.out_player_id not in new_squad_ids:
                raise HTTPException(status_code=400, detail="Outgoing player is not in your squad.")
            if t.in_player_id in new_squad_ids:
                raise HTTPException(status_code=400, detail="Incoming player is already in your squad.")
            if t.out_player_id not in all_players or t.in_player_id not in all_players:
                raise HTTPException(status_code=404, detail="Player not found.")

            p_out = all_players[t.out_player_id]
            p_in = all_players[t.in_player_id]
            if p_out["position"] != p_in["position"]:
                raise HTTPException(
                    status_code=400,
                    detail=f"Position mismatch: {p_out['short_name']} ({p_out['position']}) can only be replaced by a {p_out['position']}.",
                )

            bank = round(bank + p_out["price"] - p_in["price"], 1)
            new_squad_ids.remove(t.out_player_id)
            new_squad_ids.add(t.in_player_id)

        if bank < 0:
            raise HTTPException(status_code=400, detail=f"Insufficient funds (short by {abs(bank):.1f}M).")

        # Enforce max 3 players per EPL club
        club_counts: Dict[str, int] = {}
        for pid in new_squad_ids:
            cid = all_players[pid]["club_id"]
            club_counts[cid] = club_counts.get(cid, 0) + 1
            if club_counts[cid] > 3:
                raise HTTPException(status_code=400, detail=f"Maximum 3 players allowed from {cid.upper()}.")

        is_free_chip = mgr.get("active_chip") in ("wildcard", "free_hit")
        num_tx = len(req.transfers)
        free_avail = mgr["free_transfers"]
        paid_tx = 0 if is_free_chip else max(0, num_tx - free_avail)
        cost_pts = paid_tx * 4
        remaining_free = free_avail if is_free_chip else max(0, free_avail - num_tx)

        now_iso = datetime.now(timezone.utc).isoformat()
        for idx, t in enumerate(req.transfers):
            conn.execute(
                "UPDATE squad_picks SET player_id = ? WHERE manager_id = ? AND player_id = ?",
                (t.in_player_id, manager_id, t.out_player_id),
            )
            conn.execute(
                """
                INSERT INTO transfers_log (manager_id, gw, player_out_id, player_in_id, cost_pts, created_at)
                VALUES (?,?,?,?,?,?)
                """,
                (manager_id, current_gw, t.out_player_id, t.in_player_id, cost_pts if idx == 0 else 0, now_iso),
            )

        conn.execute(
            "UPDATE managers SET bank = ?, free_transfers = ?, total_points = total_points - ? WHERE id = ?",
            (bank, remaining_free, cost_pts, manager_id),
        )
        _sync_manager_league_points(conn, manager_id)
        conn.commit()
        return {"ok": True, "cost_pts": cost_pts, **_get_squad_payload(conn, manager_id)}
    finally:
        conn.close()


@app.get("/api/points/{manager_id}")
def get_points(manager_id: int, gw: int = Query(11, ge=10, le=16)) -> Dict[str, Any]:
    conn = get_connection()
    try:
        gw_info = conn.execute("SELECT * FROM gameweek_state WHERE gw = ?", (gw,)).fetchone()
        if not gw_info:
            raise HTTPException(status_code=404, detail="Gameweek not found")
        gw_dict = dict(gw_info)

        squad = _get_squad_payload(conn, manager_id)
        stats_rows = conn.execute("SELECT * FROM player_gw_stats WHERE gw = ?", (gw,)).fetchall()
        stats_by_pid = {r["player_id"]: dict(r) for r in stats_rows}

        clubs = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM clubs").fetchall()}
        all_players = {p["id"]: p for p in _enrich_players(conn, gw)}

        bench_boost = squad["manager"].get("active_chip") == "bench_boost"
        triple_cap = squad["manager"].get("active_chip") == "triple_captain"

        total_gw_pts = 0
        enriched_picks = []
        for pick in squad["picks"]:
            pid = pick["player_id"]
            st = stats_by_pid.get(
                pid,
                {
                    "player_id": pid, "gw": gw, "opponent_short": pick["player"]["next_fixture"]["opponent_short"],
                    "is_home": 1, "minutes": 0, "goals": 0, "assists": 0, "clean_sheet": 0,
                    "goals_conceded": 0, "saves": 0, "yellow_cards": 0, "bonus": 0, "points": 0,
                },
            )
            mult = 1
            if pick["is_captain"]:
                mult = 3 if triple_cap else 2
            display_pts = st["points"] * mult
            if pick["is_starter"] or bench_boost:
                total_gw_pts += display_pts

            enriched_picks.append({**pick, "gw_stats": st, "display_points": display_pts, "multiplier": mult})

        # Top scorers in this GW
        top_rows = conn.execute(
            """
            SELECT pgs.*, p.name, p.short_name, p.club_id, p.position, p.price
            FROM player_gw_stats pgs
            JOIN players p ON p.id = pgs.player_id
            WHERE pgs.gw = ?
            ORDER BY pgs.points DESC, pgs.goals DESC
            LIMIT 6
            """,
            (gw,),
        ).fetchall()
        top_scorers = []
        for r in top_rows:
            d = dict(r)
            c = clubs[d["club_id"]]
            d["club_short"] = c["short_en"]
            d["logo_local"] = c["logo_local_path"]
            d["logo_url"] = c["logo_remote_url"]
            d["kit_path"] = c["gk_kit_path"] if d["position"] == "GKP" else c["home_kit_path"]
            top_scorers.append(d)

        # Fixtures for this GW
        fx_rows = conn.execute("SELECT * FROM fixtures WHERE round = ? ORDER BY kickoff ASC", (gw,)).fetchall()
        fixtures = []
        for f in fx_rows:
            d = dict(f)
            d["home_club"] = clubs[d["home_id"]]
            d["away_club"] = clubs[d["away_id"]]
            fixtures.append(d)

        return {
            "gameweek": gw_dict,
            "manager": squad["manager"],
            "gw_total_points": total_gw_pts,
            "picks": enriched_picks,
            "top_scorers": top_scorers,
            "fixtures": fixtures,
        }
    finally:
        conn.close()


@app.post("/api/admin/simulate-gw/{gw}")
def simulate_live_gw(gw: int = 12, manager_id: int = 1) -> Dict[str, Any]:
    """Simulates live matchday scores & player fantasy points for a GW and updates standings."""
    conn = get_connection()
    try:
        fx_rows = conn.execute("SELECT * FROM fixtures WHERE round = ?", (gw,)).fetchall()
        if not fx_rows:
            raise HTTPException(status_code=404, detail="No fixtures for that GW")

        clubs = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM clubs").fetchall()}
        rng = random.Random(gw * 101 + 7)

        for f in fx_rows:
            hc = clubs[f["home_id"]]
            ac = clubs[f["away_id"]]
            h_goals = rng.choices([0, 1, 2, 3, 4], weights=[22, 34, 26, 12, 6])[0]
            a_goals = rng.choices([0, 1, 2, 3], weights=[30, 36, 24, 10])[0]
            if hc["fdr_rating"] > ac["fdr_rating"]:
                h_goals = max(h_goals, rng.randint(1, 3))
            conn.execute(
                "UPDATE fixtures SET status = 'LIVE', home_score = ?, away_score = ? WHERE id = ?",
                (h_goals, a_goals, f["id"]),
            )

            # Generate player GW stats for both teams
            for cid, gf, ga, opp_short, is_home in [
                (f["home_id"], h_goals, a_goals, ac["short_en"], 1),
                (f["away_id"], a_goals, h_goals, hc["short_en"], 0),
            ]:
                c_players = conn.execute("SELECT * FROM players WHERE club_id = ? ORDER BY price DESC", (cid,)).fetchall()
                rem_goals = gf
                rem_assists = max(0, gf - rng.randint(0, 1))
                for idx, p in enumerate(c_players):
                    mins = 90 if idx < 11 else rng.choice([0, 22, 30])
                    if mins == 0:
                        pts = 0
                        g, a, cs, sv, bon = 0, 0, 0, 0, 0
                    else:
                        g = 0
                        a = 0
                        if rem_goals > 0 and p["position"] in ("FWD", "MID") and (idx % 2 == 0 or rem_goals > 1):
                            g = 1
                            rem_goals -= 1
                        if rem_assists > 0 and p["position"] in ("MID", "DEF", "FWD") and rng.random() < 0.45:
                            a = 1
                            rem_assists -= 1
                        cs = 1 if (mins >= 60 and ga == 0 and p["position"] in ("GKP", "DEF", "MID")) else 0
                        sv = rng.randint(2, 6) if p["position"] == "GKP" else 0
                        bon = 3 if g >= 1 and a >= 1 else (2 if g >= 1 else (1 if cs and p["position"] == "DEF" else 0))

                        pts = 2 if mins >= 60 else 1
                        if p["position"] == "GKP":
                            pts += (4 if cs else 0) + (sv // 3) - (ga // 2)
                        elif p["position"] == "DEF":
                            pts += (4 if cs else 0) + g * 6 + a * 3 - (ga // 2)
                        elif p["position"] == "MID":
                            pts += (1 if cs else 0) + g * 5 + a * 3
                        else:
                            pts += g * 4 + a * 3
                        pts = max(0, pts + bon)

                    conn.execute(
                        """
                        INSERT INTO player_gw_stats (
                            player_id, gw, opponent_short, is_home, minutes, goals, assists,
                            clean_sheet, goals_conceded, saves, yellow_cards, bonus, points
                        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                        ON CONFLICT(player_id, gw) DO UPDATE SET
                            minutes=excluded.minutes, goals=excluded.goals, assists=excluded.assists,
                            clean_sheet=excluded.clean_sheet, goals_conceded=excluded.goals_conceded,
                            saves=excluded.saves, bonus=excluded.bonus, points=excluded.points
                        """,
                        (p["id"], gw, opp_short, is_home, mins, g, a, cs, ga, sv, 0, bon, pts),
                    )

        avg_pts = rng.randint(48, 62)
        high_pts = rng.randint(92, 114)
        conn.execute(
            "UPDATE gameweek_state SET status = 'LIVE', average_pts = ?, highest_pts = ? WHERE gw = ?",
            (avg_pts, high_pts, gw),
        )

        # Update GW points & sync league standings for all registered managers
        stats_rows = conn.execute("SELECT player_id, points FROM player_gw_stats WHERE gw = ?", (gw,)).fetchall()
        pts_by_pid = {r["player_id"]: r["points"] for r in stats_rows}
        all_mgrs = conn.execute("SELECT id, active_chip, total_points, gw_points FROM managers").fetchall()
        for m in all_mgrs:
            mid = m["id"]
            picks = conn.execute("SELECT * FROM squad_picks WHERE manager_id = ?", (mid,)).fetchall()
            bench_boost = m["active_chip"] == "bench_boost"
            triple_cap = m["active_chip"] == "triple_captain"
            gw_sum = 0
            for pk in picks:
                if pk["is_starter"] or bench_boost:
                    mult = (3 if triple_cap else 2) if pk["is_captain"] else 1
                    gw_sum += pts_by_pid.get(pk["player_id"], 0) * mult
            delta = gw_sum - (m["gw_points"] if gw == _get_current_gw(conn) and m["gw_points"] > 0 else 0)
            conn.execute(
                "UPDATE managers SET gw_points = ?, total_points = total_points + ? WHERE id = ?",
                (gw_sum, max(0, delta) if gw == 12 else 0, mid),
            )
            _sync_manager_league_points(conn, mid)

        conn.commit()
        return {"ok": True, "gw": gw, "status": "LIVE"}
    finally:
        conn.close()


@app.get("/api/leagues/{manager_id}")
def get_leagues(manager_id: int) -> Dict[str, Any]:
    conn = get_connection()
    try:
        member_league_ids = {
            r["league_id"]
            for r in conn.execute("SELECT league_id FROM league_members WHERE manager_id = ?", (manager_id,)).fetchall()
        }
        leagues_rows = conn.execute("SELECT * FROM leagues ORDER BY id ASC").fetchall()
        leagues = []
        for l in leagues_rows:
            if l["id"] not in member_league_ids and l["league_type"] != "GLOBAL":
                continue
            ld = dict(l)
            members = [
                dict(m)
                for m in conn.execute(
                    "SELECT * FROM league_members WHERE league_id = ? ORDER BY total_points DESC, gw_points DESC",
                    (ld["id"],),
                ).fetchall()
            ]
            for idx, m in enumerate(members, 1):
                m["rank"] = idx
                m["is_user"] = m["manager_id"] == manager_id
            ld["members"] = members
            user_member = next((m for m in members if m["is_user"]), None)
            ld["user_rank"] = user_member["rank"] if user_member else None
            leagues.append(ld)

        h2h = next((l for l in leagues if l["league_type"] == "H2H"), None)
        h2h_matchup = None
        if h2h and len(h2h["members"]) >= 2:
            user_m = next((m for m in h2h["members"] if m["is_user"]), h2h["members"][0])
            opp_m = next((m for m in h2h["members"] if m["id"] != user_m["id"]), h2h["members"][1])
            h2h_matchup = {
                "league_name": h2h["name"],
                "gw": _get_current_gw(conn),
                "home": user_m,
                "away": opp_m,
            }

        return {"leagues": leagues, "h2h_matchup": h2h_matchup}
    finally:
        conn.close()


@app.post("/api/leagues/{manager_id}/create")
def create_league(manager_id: int, req: CreateLeagueRequest) -> Dict[str, Any]:
    conn = get_connection()
    try:
        name = req.name.strip()
        if len(name) < 3:
            raise HTTPException(status_code=400, detail="League name must be at least 3 characters.")

        mgr = dict(conn.execute("SELECT * FROM managers WHERE id = ?", (manager_id,)).fetchone())
        code = "EPL-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
        ltype = req.league_type if req.league_type in ("CLASSIC", "H2H") else "CLASSIC"

        cur = conn.cursor()
        cur.execute(
            "INSERT INTO leagues (name, league_type, invite_code, created_by) VALUES (?,?,?,?)",
            (name, ltype, code, manager_id),
        )
        lid = cur.lastrowid
        cur.execute(
            "INSERT INTO league_members (league_id, manager_id, team_name, manager_name, gw_points, total_points, prev_rank, is_user) VALUES (?,?,?,?,?,?,?,?)",
            (lid, manager_id, mgr["team_name"], mgr["manager_name"], mgr["gw_points"], mgr["total_points"], 1, 1),
        )
        conn.commit()
        return {"ok": True, "league_id": lid, "invite_code": code, **get_leagues(manager_id)}
    finally:
        conn.close()


@app.post("/api/leagues/{manager_id}/join")
def join_league(manager_id: int, req: JoinLeagueRequest) -> Dict[str, Any]:
    conn = get_connection()
    try:
        code = req.invite_code.strip().upper()
        league = conn.execute("SELECT * FROM leagues WHERE UPPER(invite_code) = ?", (code,)).fetchone()
        if not league:
            raise HTTPException(status_code=404, detail=f"No league found with code '{code}'.")

        exists = conn.execute(
            "SELECT id FROM league_members WHERE league_id = ? AND manager_id = ?",
            (league["id"], manager_id),
        ).fetchone()
        if exists:
            raise HTTPException(status_code=400, detail="You are already a member of this league.")

        _join_league_by_code(conn, manager_id, code)
        conn.commit()
        return {"ok": True, "league_id": league["id"], "league_name": league["name"], **get_leagues(manager_id)}
    finally:
        conn.close()


@app.get("/api/fixtures")
def get_fixtures(gw: int = Query(12, ge=10, le=16)) -> Dict[str, Any]:
    conn = get_connection()
    try:
        clubs = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM clubs ORDER BY pts DESC").fetchall()}
        fx_rows = conn.execute("SELECT * FROM fixtures WHERE round = ? ORDER BY kickoff ASC", (gw,)).fetchall()
        fixtures = []
        for f in fx_rows:
            d = dict(f)
            d["home_club"] = clubs[d["home_id"]]
            d["away_club"] = clubs[d["away_id"]]
            fixtures.append(d)

        # Build 5-GW FDR matrix (GW12 - GW16)
        fdr_rounds = [12, 13, 14, 15, 16]
        all_fdr_fx = conn.execute(
            "SELECT * FROM fixtures WHERE round IN (12,13,14,15,16) ORDER BY round ASC"
        ).fetchall()

        matrix_by_club: Dict[str, Dict[int, Dict[str, Any]]] = {cid: {} for cid in clubs}
        for f in all_fdr_fx:
            hc = clubs[f["home_id"]]
            ac = clubs[f["away_id"]]
            matrix_by_club[f["home_id"]][f["round"]] = {
                "opponent_short": ac["short_en"],
                "opponent_name": ac["name_en"],
                "venue": "H",
                "fdr": ac["fdr_rating"],
            }
            matrix_by_club[f["away_id"]][f["round"]] = {
                "opponent_short": hc["short_en"],
                "opponent_name": hc["name_en"],
                "venue": "A",
                "fdr": min(5, hc["fdr_rating"] + (1 if hc["fdr_rating"] < 5 else 0)),
            }

        fdr_matrix = []
        for cid, c in clubs.items():
            cells = [matrix_by_club[cid].get(r, {"opponent_short": "BYE", "venue": "-", "fdr": 1}) for r in fdr_rounds]
            avg_fdr = round(sum(cell["fdr"] for cell in cells) / len(cells), 2)
            fdr_matrix.append({"club": c, "cells": cells, "avg_fdr": avg_fdr})

        return {
            "gw": gw,
            "fdr_rounds": fdr_rounds,
            "fixtures": fixtures,
            "fdr_matrix": fdr_matrix,
        }
    finally:
        conn.close()


# Static assets & SPA entry
app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")
