"""
Infonix authentication & authorization.
Password hashing via PBKDF2-HMAC-SHA256 (stdlib), opaque session tokens
stored in the sessions table. No external dependencies.
"""
import hashlib
import hmac
import os
import secrets
import time
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, Request, status

from db import db, now_iso

TOKEN_TTL_HOURS = int(os.environ.get("INFONIX_TOKEN_TTL_HOURS", "168"))  # 7 days
PBKDF2_ITERATIONS = 200_000


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, iters, salt, hexhash = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), int(iters))
        return hmac.compare_digest(dk.hex(), hexhash)
    except (ValueError, AttributeError):
        return False


def create_user(email: str, name: str, password: str, is_creator: bool = False):
    """Register a user. Returns (user_dict, token) or raises on conflict."""
    email = email.strip().lower()
    if not email or not password:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Email and password are required")
    if len(password) < 8:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Password must be at least 8 characters")
    with db() as conn:
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
        uid = "u_" + secrets.token_hex(8)
        conn.execute(
            "INSERT INTO users (id, email, name, password_hash, avatar, is_creator, created_at) VALUES (?,?,?,?,?,?,?)",
            (uid, email, name or email.split("@")[0], hash_password(password),
             f"https://picsum.photos/seed/{uid}/100/100", 1 if is_creator else 0, now_iso()),
        )
        token = _create_session(conn, uid)
    return _get_user(uid), token


def login(email: str, password: str):
    email = email.strip().lower()
    with db() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if not row or not verify_password(password, row["password_hash"]):
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
        token = _create_session(conn, row["id"])
    return dict(row), token


def _create_session(conn, user_id: str) -> str:
    token = secrets.token_urlsafe(32)
    expires = (datetime.now(timezone.utc) + timedelta(hours=TOKEN_TTL_HOURS)).isoformat()
    conn.execute("INSERT INTO sessions (token, user_id, created_at, expires_at) VALUES (?,?,?,?)",
                 (token, user_id, now_iso(), expires))
    return token


def _get_user(user_id: str):
    with db() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return dict(row) if row else None


def revoke_token(token: str):
    with db() as conn:
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))


def get_current_user(request: Request) -> dict:
    """FastAPI dependency: resolve the bearer token to a user, or 401."""
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Authentication required")
    token = auth[7:].strip()
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Authentication required")
    with db() as conn:
        row = conn.execute(
            "SELECT u.* FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token = ? AND s.expires_at > ?",
            (token, now_iso()),
        ).fetchone()
    if not row:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")
    return dict(row)


# Convenience dependency alias
CurrentUser = Depends(get_current_user)
