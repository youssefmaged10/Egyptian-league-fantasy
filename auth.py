import hashlib
import hmac
import secrets
from datetime import datetime, timezone
from typing import Optional


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: Optional[str]) -> bool:
    if not stored_hash or "$" not in stored_hash:
        return False
    salt, expected_hex = stored_hash.split("$", 1)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return hmac.compare_digest(dk.hex(), expected_hex)


def create_session(conn, manager_id: int) -> str:
    token = secrets.token_urlsafe(32)
    now_iso = datetime.now(timezone.utc).isoformat()
    conn.execute(
        "INSERT INTO sessions (token, manager_id, created_at) VALUES (?,?,?)",
        (token, manager_id, now_iso),
    )
    return token


def resolve_session_manager(conn, token: Optional[str]) -> Optional[int]:
    if not token:
        return None
    row = conn.execute("SELECT manager_id FROM sessions WHERE token = ?", (token,)).fetchone()
    return int(row["manager_id"]) if row else None
