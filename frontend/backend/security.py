"""
Infonix security helpers: input validation, rate limiting, upload limits.
No external dependencies — in-memory sliding-window rate limiter.
"""
import re
import time
from collections import defaultdict, deque

from fastapi import HTTPException, status

# ---- Validation limits ----
MAX_TITLE_LEN = 200
MAX_DESC_LEN = 5000
MAX_TAGS = 10
MAX_TAG_LEN = 40
MAX_COMMENT_LEN = 1000
MAX_SEARCH_LEN = 200
MAX_UPLOAD_MB = 200  # studio metadata only in this build; enforced on any file


def validate_title(title: str) -> str:
    title = (title or "").strip()
    if not title:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Title is required")
    if len(title) > MAX_TITLE_LEN:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Title exceeds {MAX_TITLE_LEN} characters")
    return title


def validate_description(desc: str) -> str:
    desc = (desc or "").strip()
    if len(desc) > MAX_DESC_LEN:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Description exceeds {MAX_DESC_LEN} characters")
    return desc


def validate_tags(tags) -> list:
    if not isinstance(tags, list):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Tags must be a list")
    if len(tags) > MAX_TAGS:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Too many tags (max {MAX_TAGS})")
    clean = []
    for t in tags:
        t = str(t).strip().lower()
        if not t or len(t) > MAX_TAG_LEN:
            continue
        if t not in clean:
            clean.append(t)
    return clean


def validate_comment(text: str) -> str:
    text = (text or "").strip()
    if not text:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Comment cannot be empty")
    if len(text) > MAX_COMMENT_LEN:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Comment exceeds {MAX_COMMENT_LEN} characters")
    return text


def validate_search(q: str) -> str:
    q = (q or "").strip()
    if len(q) > MAX_SEARCH_LEN:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Search query exceeds {MAX_SEARCH_LEN} characters")
    return q


def validate_duration(duration: str) -> str:
    duration = (duration or "").strip()
    if duration and not re.match(r"^\d{1,2}:\d{2}(:\d{2})?$", duration):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Duration must be in mm:ss or hh:mm:ss format")
    return duration


# ---- Rate limiting (in-memory sliding window per IP+route) ----
_buckets = defaultdict(deque)


def rate_limit(key: str, limit: int, window: int = 60):
    """Raise 429 if `limit` requests for `key` exceed `window` seconds."""
    now = time.time()
    b = _buckets[key]
    while b and b[0] <= now - window:
        b.popleft()
    if len(b) >= limit:
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            f"Rate limit exceeded: max {limit} requests per {window}s",
        )
    b.append(now)


def client_ip(request) -> str:
    fwd = request.headers.get("x-forwarded-for", "")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def reset_rate_limits():
    """Clear all rate-limit buckets (used in tests)."""
    _buckets.clear()
