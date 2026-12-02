# Infonix Roadmap

> Status legend: ✅ Implemented · 🧪 Demo/prototype · 🚧 Planned

## Phase 0 — Foundation ✅
- [x] Vision, README, architecture
- [x] Frontend: Home + Watch + Sparks + Papers + Channels + Studio + Library + Directory
- [x] Backend: videos, sparks, comments, likes, saves, subscriptions, studio, multi-source paper search
- [x] SQLite persistence layer (durable, file-backed)
- [x] Automated backend test suite + frontend production build

## Phase 1 — MVP (Free, live) ✅
- [x] Real free auth: register / login / logout (PBKDF2 hashing + session tokens)
- [x] Channels + curated 74-channel directory
- [x] Creator Studio: save video & spark **metadata** (🧪 prototype — no real file storage)
- [x] Sparks vertical feed (like/save)
- [x] Paper search (arXiv + OpenAlex + Semantic Scholar + Unpaywall OA)
- [x] Comments, likes, saves, subscriptions (SQLite-backed)
- [x] Security: input validation, rate limiting, secure CORS, error handling

## Phase 2 — Creator & Quality 🚧
- [ ] Real video storage (S3 / Cloudflare Stream) + HLS streaming 🚧
- [ ] Whisper transcripts for real summaries 🚧
- [ ] Wire real LLM (OpenAI/Claude/Gemini/Grok) behind free tier — **replaces the demo AI** 🚧
- [ ] AI Insights: replace templated demo with source-grounded summaries, citations, timestamps 🚧
- [ ] Citation linking: video ↔ paper ↔ dataset 🚧
- [ ] Recommendation v1 (quality-weighted, not outrage-weighted) 🚧

## Phase 3 — Scale 🚧
- [ ] Production DB/cache upgrade (Postgres + Redis) over SQLite 🚧
- [ ] Mobile app (React Native) 🚧
- [ ] Live streams, playlists, collections 🚧
- [ ] Institutional library integration (legal access) 🚧
- [ ] Offline mode, downloads 🚧

## Phase 4 — Moat 🚧
- [ ] Slop detection: downrank AI spam, clickbait
- [ ] Verified creator program
- [ ] Open API for educators
