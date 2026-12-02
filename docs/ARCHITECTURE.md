# Infonix Architecture

> Status legend: ✅ Implemented · 🧪 Demo/prototype · 🚧 Planned

## High-Level
```
[React Frontend] <---> [FastAPI Backend] <---> [SQLite (durable, file-backed)]
                           |                       |
                           +-> [arXiv / OpenAlex / Semantic Scholar / Unpaywall]   ✅
                           +-> [Video Storage (S3/Cloudflare Stream)]              🚧 Planned
                           +-> [LLM Service (summaries, Q&A)]                      🧪 Demo
                           +-> [Whisper (transcripts)]                             🚧 Planned
```

## Frontend ✅
- React + Vite + React Router + custom CSS (dark, YouTube-style UI)
- Pages: `/` (Home feed), `/watch/:id`, `/sparks`, `/papers`, `/channels`,
  `/channel/:name`, `/studio`, `/library`, `/directory`
- `src/api.js` — real API client (no silent mock-data fallback; surfaces errors)
- `src/components/State.jsx` — shared loading / error / empty states
- Mobile-responsive (2-col grids under 760px, fixed bottom nav)

## Backend (FastAPI) ✅
- `/api/videos`, `/api/videos/{id}` — list, search, detail
- `/api/sparks` — vertical feed
- `/api/channels`, `/api/channels/{name}`, `/api/directory` — channels + 74 curated directory
- `/api/papers/search` — merged results from arXiv + OpenAlex + Semantic Scholar + Unpaywall
- `/api/comments/{id}` (GET/POST), `/api/like`, `/api/save`, `/api/subscribe`, `/api/library/{user_id}`
- `/api/studio/videos`, `/api/studio/sparks` — **metadata-only** upload (🧪 prototype)
- `/api/ai/summarize`, `/api/ai/ask`, `/api/ai/flashcards` — **clearly-labelled demo** (🧪)
- `/api/auth/register`, `/api/auth/login`, `/api/auth/me`, `/api/auth/logout` ✅ (PBKDF2 + sessions)

### Backend modules
- `main.py` — routes, seed data, paper search, AI demo, directory enrichment
- `db.py` — SQLite persistence layer (schema, thread-local connections, WAL)
- `auth.py` — password hashing, session tokens, `get_current_user` dependency
- `security.py` — input validation, rate limiting, upload limits

## Data Model (SQLite) ✅
- `users` (id, email, name, password_hash, avatar, is_creator, created_at)
- `sessions` (token, user_id, created_at, expires_at)
- `channels` (id, name, owner_id, subscribers, avatar, bio, handle, category, curated)
- `videos` (id, title, channel, description, tags, duration, thumb, views, likes, paper_id, type, video_url)
- `sparks` (id, title, creator, thumb, duration, video_id, tags, likes)
- `comments`, `likes`, `saves`, `subscriptions`

## Auth & Security ✅
- Passwords: PBKDF2-HMAC-SHA256 (200k iterations), stdlib only
- Sessions: opaque random tokens, 7-day TTL, stored in `sessions` table
- CORS: explicit origin allowlist (no wildcard + credentials)
- Rate limiting: in-memory sliding window per IP+route
- Input validation: title/description/tag/comment/duration/search limits

## Paper Integration (Legal-first) ✅
- arXiv API: `export.arxiv.org/api/query`
- Semantic Scholar Graph API
- OpenAlex API
- Unpaywall API for OA PDF enrichment
- Results are deduped across sources. Sci-Hub is **not** hosted or scraped.

## AI Insights Pipeline 🧪 Demo (planned to be real)
**Current state (demo):** returns templated, clearly-labelled demo text. No LLM is
connected; no citations or timestamps are fabricated.

**Planned pipeline:**
1. Get transcript (Whisper) or paper text (PDF parse)
2. Chunk + embed
3. LLM generates: TL;DR, key points, flashcards, quiz
4. Return with real timestamps / page numbers for verification

## Video Pipeline 🚧 Planned
Upload → Transcode (HLS) → Thumbnail → Whisper transcript → AI summary → Publish
(Real file upload + streaming are not implemented; Creator Studio currently stores
metadata only and is labelled as a prototype.)
