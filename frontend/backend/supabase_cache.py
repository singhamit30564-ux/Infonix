"""
Infonix Supabase integration — cache + light storage (PostgREST REST API).

Connects the Infonix backend to a Supabase Postgres project for:
  * `infonix_cache`  — key/value JSONB cache (e.g. YouTube directory enrichment)
  * `infonix_media`  — light storage: metadata records for uploaded files

Design:
- Uses the PostgREST REST API directly via httpx (no extra SDK dependency).
- Reads `SUPABASE_URL` + `SUPABASE_SERVICE_ROLE_KEY` from the environment.
- GRACEFUL DEGRADATION: if Supabase is not configured or any call fails,
  every helper returns a neutral fallback and never raises, so the backend
  keeps working on SQLite / in-memory state.
"""
import json
import logging
import os
import time
from datetime import datetime, timezone

import httpx

log = logging.getLogger("infonix.supabase")

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")
ENABLED = bool(SUPABASE_URL and SUPABASE_KEY)

_HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json",
    # ask PostgREST to return stored representations on insert
    "Prefer": "return=representation",
}


def _client(timeout=15.0):
    return httpx.Client(timeout=timeout, headers=_HEADERS)


def available():
    """True when Supabase credentials are configured."""
    return ENABLED


# ---------------------------------------------------------------------------
# CACHE
# ---------------------------------------------------------------------------
def cache_get(cache_key):
    """Return (value, cached) for a cache key. value is None if missing/expired/error."""
    if not ENABLED:
        return None, False
    try:
        with _client() as c:
            r = c.get(
                f"{SUPABASE_URL}/rest/v1/infonix_cache",
                params={"cache_key": f"eq.{cache_key}", "select": "cache_value,content_type,expires_at"},
            )
            if r.status_code != 200 or not r.json():
                return None, False
            row = r.json()[0]
            expires_at = row.get("expires_at")
            if expires_at:
                if _expired(expires_at):
                    cache_delete(cache_key)
                    return None, False
            value = row.get("cache_value")
            if isinstance(value, str):
                value = json.loads(value)
            return value, True
    except Exception as exc:  # network / auth / parse — never break the request
        log.warning("supabase cache_get failed: %s", exc)
        return None, False


def cache_set(cache_key, value, ttl_seconds=None, content_type="application/json"):
    """Persist a value to the cache. Returns True on success."""
    if not ENABLED:
        return False
    expires_at = None
    if ttl_seconds:
        expires_at = datetime.now(timezone.utc).timestamp() + ttl_seconds
    try:
        with _client() as c:
            payload = {
                "cache_key": cache_key,
                "cache_value": json.dumps(value),
                "content_type": content_type,
            }
            if expires_at:
                payload["expires_at"] = datetime.fromtimestamp(expires_at, tz=timezone.utc).isoformat()
            r = c.post(f"{SUPABASE_URL}/rest/v1/infonix_cache", json=payload)
            if r.status_code in (201, 200):
                return True
            # tolerate unique-violation (already exists) by upserting
            if r.status_code == 409 or "duplicate" in r.text.lower():
                r = c.put(
                    f"{SUPABASE_URL}/rest/v1/infonix_cache",
                    json={**payload, "cache_key": f"eq.{cache_key}"},
                )
                return r.status_code in (200, 204)
            log.warning("supabase cache_set failed: %s %s", r.status_code, r.text[:200])
            return False
    except Exception as exc:
        log.warning("supabase cache_set failed: %s", exc)
        return False


def cache_delete(cache_key):
    if not ENABLED:
        return False
    try:
        with _client() as c:
            r = c.delete(f"{SUPABASE_URL}/rest/v1/infonix_cache", params={"cache_key": f"eq.{cache_key}"})
            return r.status_code in (200, 204)
    except Exception as exc:
        log.warning("supabase cache_delete failed: %s", exc)
        return False


def _expired(expires_at):
    """expires_at may be ISO string or epoch-ish; return True if past."""
    if isinstance(expires_at, (int, float)):
        return time.time() > expires_at
    try:
        dt = datetime.fromisoformat(str(expires_at).replace("Z", "+00:00"))
        return datetime.now(timezone.utc) > dt
    except ValueError:
        return False


# ---------------------------------------------------------------------------
# LIGHT STORAGE — media metadata
# ---------------------------------------------------------------------------
def media_record(filename, content_type, byte_size, object_key):
    """Insert a media metadata record. Returns the stored record or None on failure."""
    if not ENABLED:
        return None
    try:
        with _client() as c:
            r = c.post(
                f"{SUPABASE_URL}/rest/v1/infonix_media",
                json={
                    "filename": filename,
                    "content_type": content_type,
                    "byte_size": byte_size,
                    "object_key": object_key,
                },
            )
            if r.status_code in (201, 200) and r.json():
                return r.json()[0]
            log.warning("supabase media_record failed: %s %s", r.status_code, r.text[:200])
            return None
    except Exception as exc:
        log.warning("supabase media_record failed: %s", exc)
        return None


def media_list():
    """Return all media metadata records (light storage listing)."""
    if not ENABLED:
        return []
    try:
        with _client() as c:
            r = c.get(f"{SUPABASE_URL}/rest/v1/infonix_media", params={"select": "*"})
            return r.json() if r.status_code == 200 else []
    except Exception as exc:
        log.warning("supabase media_list failed: %s", exc)
        return []
