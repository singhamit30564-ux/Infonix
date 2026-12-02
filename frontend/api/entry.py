"""Vercel serverless entry point for the Infonix FastAPI backend.

Vercel mounts a plain (non-Next) serverless function at the *literal* path of
its file, so a file named `api/[...path].py` is only reachable at the literal
`/api/[...path]` — it does NOT act as a catch-all, and real API calls fall
through to the SPA rewrite (returning index.html / 404).

Fix: this function lives at `api/entry.py` (mounted at `/api/entry`). vercel.json
rewrites every `/api/*` request to `/api/entry?__path=/api/<rest>`, forwarding
the original path. We rebuild the original URL here (path + query string) and
dispatch it to the FastAPI ASGI app.

Vercel merges the original query string alongside `__path`, so search/filter
params (?q=, ?refresh=) are preserved.
"""
import os
import sys
from urllib.parse import parse_qsl, urlencode

# Serverless filesystems are ephemeral; use a writable path for SQLite.
os.environ.setdefault("INFONIX_DB", "/tmp/infonix.db")

# Make the backend package (in frontend/backend/) importable from this function.
BACKEND_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "backend")
)
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from starlette.requests import Request
from starlette.responses import Response

from main import app, init_db, seed_if_empty

# Serverless has no reliable ASGI lifespan, so initialize + seed on first use.
_initialized = False


def _ensure_ready():
    global _initialized
    if not _initialized:
        try:
            init_db()
            seed_if_empty()
        except Exception:
            # Don't crash the function on a transient DB issue; let the app
            # handle it per-request.
            pass
        _initialized = True


async def handler(request: Request, context) -> Response:
    _ensure_ready()

    body = await request.body()

    # Reconstruct the original path Vercel stripped via the rewrite.
    # Rewrite: /api/(.*)  ->  /api/entry?__path=/api/$1
    # Vercel merges the original query string in alongside __path.
    params = parse_qsl(request.url.query, keep_blank_values=True)
    original_path = "/api"
    remaining = []
    for k, v in params:
        if k == "__path":
            original_path = v or original_path
        else:
            remaining.append((k, v))
    forward_query = urlencode(remaining).encode()

    scope = {
        **request.scope,
        "type": "http",
        "http_version": "1.1",
        "method": request.method,
        "path": original_path,
        "raw_path": original_path.encode(),
        "root_path": "",
        "query_string": forward_query,
        "headers": [
            (k.lower().encode("latin-1"), v.encode("latin-1"))
            for k, v in request.headers.items()
        ],
        "client": request.client,
        "scheme": request.url.scheme,
    }

    status_code = 200
    response_headers = []
    response_body = b""

    async def receive():
        return {"type": "http.request", "body": body, "more_body": False}

    async def send(message):
        nonlocal status_code, response_headers, response_body
        if message["type"] == "http.response.start":
            status_code = message["status"]
            response_headers = message.get("headers", [])
        elif message["type"] == "http.response.body":
            response_body += message.get("body", b"")

    await app(scope, receive, send)

    headers = {}
    for k, v in response_headers:
        headers[k.decode("latin-1")] = v.decode("latin-1")

    return Response(response_body, status_code=status_code, headers=headers)
