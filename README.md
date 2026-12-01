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

| Layer | Tech |
|-------|------|
| Frontend | React + Vite + custom CSS (dark, YouTube-style UI) |
| Backend | FastAPI (Python) |
| DB | PostgreSQL + Redis (planned) |
| Video | Cloudflare Stream / S3 + HLS (planned) |
| Search | arXiv API, OpenAlex, Semantic Scholar, Unpaywall |
| AI | LLM API (summaries, Q&A, flashcards) + Whisper (transcripts) — mocked in prototype |
| Auth | Clerk / Supabase Auth (planned) |

---

## Repo Structure

```
Infonix/
├── frontend/          # React + Vite (Home, Watch, Sparks, Papers, Channels, Studio, Library)
│   └── src/
│       ├── pages/     # Home, Watch, Sparks, Papers, Channels, Channel, Studio, Library
│       ├── App.jsx    # Routing + nav
│       ├── api.js     # API client
│       └── styles.css # Dark, YouTube-style UI
├── backend/           # FastAPI (videos, sparks, papers, comments, AI, studio)
│   └── main.py        # Full free-tier API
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
- [ ] MVP: Video feed + Sparks vertical feed + Paper search (arXiv)
- [ ] AI Insights v1: Summarize + Ask
- [ ] Upload, channels, comments, likes
- [ ] Mobile app (React Native)
- [ ] Creator studio

See [docs/ROADMAP.md](docs/ROADMAP.md) for full plan.

---

## License

MIT — see [LICENSE](LICENSE)
