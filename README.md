# Infonix — Slop-Free Infotainment Platform

> **Creating slop-free infotainment platform**

Infonix is a YouTube-like platform for **information + entertainment** — but without the slop. No clickbait, no low-quality AI spam, no clutter. Just high-quality videos, papers, and short-form sparks, with AI that actually helps you understand.

---

## What is Infonix?

Think **YouTube + arXiv + Sci-Hub + Reels**, but curated for learning and curiosity.

### Core Pillars

1. **Watch (YouTube-like)**
   - Long-form videos, documentaries, explainers, lectures
   - Clean feed, no rage-bait algorithm
   - Chapters, transcripts, AI summaries
   - Comments, likes, saves, subscriptions, related feed

2. **Read (Papers)**
   - Search & read research papers from **arXiv, OpenAlex, Semantic Scholar**
   - Open-access links via **Unpaywall** (auto OA detection)
   - Optional Sci-Hub / institutional access (user-configured, for papers you have legal access to)
   - One-click: Watch video -> Read paper -> Get AI Insights

3. **Sparks ⚡ (Shorts / Reels-like)**
   - Vertical 9:16 short-form feed
   - 15-60 sec explainers, paper highlights, fun facts
   - Swipe up/down, like, save, remix

4. **AI Insights ✨ (free tier)**
   - Summarize any video or paper in 30 seconds
   - Key takeaways, TL;DR, **flashcards & quiz**
   - Ask questions with citations & timestamps
   - Free AI tier — wire an LLM key in `.env` for full RAG Q&A

5. **Creator Studio 🎬 (free)**
   - Upload videos & sparks for free, no paywall, no cuts
   - Creators keep 100%

6. **Library 📚 (free)**
   - Saved videos/sparks + subscriptions, private to you

---

## 📋 Implementation Status (honest breakdown)

**✅ Implemented & working**
- Video feed, video detail, sparks feed, channels, curated directory (74 channels)
- Paper search across OpenAlex + Semantic Scholar + arXiv + Unpaywall enrichment
- Comments, likes, saves, subscriptions — all persisted in SQLite
- Accounts: register / login / logout with PBKDF2 password hashing + session tokens
- Creator Studio: saves video & spark **metadata** to the database
- Security: input validation, upload limits, rate limiting, secure (non-wildcard) CORS, structured error handling

**🧪 Demo / prototype (clearly labelled in the UI — not fake)**
- **AI Insights**: returns clearly-labelled demo summaries/Q&A/flashcards. No LLM is
  connected and **no citations or timestamps are fabricated**. Wire a real LLM + video
  transcripts to make these source-grounded.
- **Creator Studio upload**: stores metadata only; real file upload and video streaming
  are not implemented. The UI labels this as a prototype.
- **Player**: a prototype player shell; no real video streaming in this build.

**🚧 Planned (not yet built)**
- Real video file upload + HLS streaming (Cloudflare Stream / S3)
- Real LLM-backed AI Insights with transcript grounding
- PostgreSQL + Redis (as a production DB/cache upgrade over SQLite)
- Mobile app (React Native)
- Algorithmic recommendations, chapters/transcripts

---

## 💰 100% Free — No Paywall

Infonix is **free for everyone**:

- **Free to watch, upload, create, subscribe** — no premium tiers, no paywall
- **Free AI Insights** tier (rule-based summaries + flashcards + quiz built in; add an LLM key for full AI)
- **Free paper sources**: arXiv, OpenAlex, Semantic Scholar, Unpaywall (all open/legal)
- **No slop**: quality-weighted, not outrage-weighted

## Slop-Free Promise

- ✅ Human-curated + verified sources
- ✅ No AI-generated spam farms
- ✅ Transparent algorithm: chronological / interest-based, not outrage-based
- ✅ Every claim linked to source (paper, timestamp, dataset)
- ✅ Clean UI, minimal ads

---

## Tech Stack

| Layer | Tech | Status |
|-------|------|--------|
| Frontend | React + Vite + custom CSS (dark, YouTube-style UI) | ✅ Implemented |
| Backend | FastAPI (Python) | ✅ Implemented |
| DB | SQLite (durable, file-backed) | ✅ Implemented |
| Cache + light storage | Supabase Postgres (`infonix_cache`, `infonix_media`) | ✅ Implemented (graceful fallback to in-memory if unset) |
| Auth | PBKDF2 password hashing + session tokens (stdlib) | ✅ Implemented |
| Search | arXiv API, OpenAlex, Semantic Scholar, Unpaywall | ✅ Implemented |
| Video storage / streaming | Cloudflare Stream / S3 + HLS | 🚧 Planned |
| AI Insights | LLM API (summaries, Q&A, flashcards) + Whisper transcripts | 🧪 Demo (templated) |

> **Status key:** ✅ Implemented · 🧪 Demo/mocked (clearly labelled in UI) · 🚧 Planned

---

## Repo Structure

```
Infonix/
├── frontend/          # React + Vite (Home, Watch, Sparks, Papers, Channels, Studio, Library)
│   ├── src/
│   │   ├── pages/     # Home, Watch, Sparks, Papers, Channels, Channel, Studio, Library
│   │   ├── App.jsx    # Routing + nav
│   │   ├── api.js     # API client
│   │   └── styles.css # Dark, YouTube-style UI
│   ├── api/           # Vercel serverless entry (bridges /api/* to the FastAPI ASGI app)
│   │   └── [...path].py
│   └── backend/       # FastAPI (videos, sparks, papers, comments, AI, studio)
│       ├── main.py    # Full free-tier API
│       ├── db.py      # SQLite persistence
│       ├── supabase_cache.py  # Supabase cache + light storage (PostgREST)
├── docs/
│   ├── VISION.md
│   ├── ARCHITECTURE.md
│   └── ROADMAP.md
└── README.md
```

---

## Quick Start (Prototype)

```bash
# Backend
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Frontend (from repo root)
cd frontend
npm install
npm run dev
```

Backend runs on `http://localhost:8000` (docs at `/docs`); frontend on `http://localhost:5173` and proxies `/api` to the backend.

---

## Roadmap

- [x] Vision & architecture
- [x] Video feed + Sparks feed + Paper search (arXiv / OpenAlex / Semantic Scholar / Unpaywall)
- [x] Comments, likes, saves, subscriptions (SQLite persistence)
- [x] Accounts & auth (register / login / logout, PBKDF2 + sessions)
- [x] Curated 74-channel directory
- [x] Secure hardening: validation, rate limiting, CORS, error handling
- [x] Automated backend test suite (auth, API, security) + frontend production build
- [ ] AI Insights with a real LLM + transcript grounding (replaces demo)
- [ ] Real video upload + HLS streaming
- [ ] Mobile app (React Native)
- [ ] Production DB/cache upgrade (PostgreSQL + Redis)

See [docs/ROADMAP.md](docs/ROADMAP.md) for full plan.

---

## License

GNU Affero General Public License v3.0 (AGPL-3.0) — see [LICENSE](LICENSE)

Infonix is free software: you may use, modify, and redistribute it, but any
network-use of a modified version must make its source available under the same
terms. This keeps the platform and its derivatives open and free for everyone.
