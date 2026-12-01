"""Vercel serverless entry point for the Infonix FastAPI backend.

This bridges HTTP requests to the ASGI app so that /api/* is served as JSON
instead of being swallowed by the SPA catch-all rewrite (which returned
index.html and caused "Unexpected token '<'" errors in the frontend).

Vercel routes API functions BEFORE rewrites, so /api/* hits this function and
everything else falls through to the SPA rewrite in vercel.json.

The Vercel project root is frontend/, so the backend package (frontend/backend/)
is bundled alongside this function and importable at runtime.
"""
import os
import sys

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

    scope = {
        **request.scope,
        "type": "http",
        "http_version": "1.1",
        "method": request.method,
        "path": request.url.path,
        "raw_path": request.url.path.encode(),
        "query_string": request.url.query.encode(),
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
