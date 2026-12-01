# Infonix Roadmap

## Phase 0 — Foundation (Done)
- [x] Vision, README, architecture
- [x] Frontend: Home + Watch + Sparks + Papers + Channels + Studio + Library
- [x] Backend: videos, sparks, comments, likes, saves, subscriptions, studio, multi-source paper search, free AI tier

## Phase 1 — MVP (Free, live)
- [x] Free auth (demo, no sign-up needed)
- [x] Channels, upload (video + spark) for free
- [x] Sparks vertical feed (9:16, like/save)
- [x] Paper search (arXiv + OpenAlex + Semantic Scholar + Unpaywall OA)
- [x] AI Insights: summarize, ask, flashcards, quiz (free tier)
- [x] Comments, likes, saves, subscriptions

## Phase 2 — Creator & Quality
- [ ] Real video storage (S3 / Cloudflare Stream) + HLS
- [ ] Whisper transcripts for real summaries
- [ ] Wire real LLM (OpenAI/Claude/Gemini/Grok) behind free tier
- [ ] Citation linking: video ↔ paper ↔ dataset
- [ ] Recommendation v1 (quality-weighted, not outrage-weighted)

## Phase 3 — Scale
- [ ] Full auth (Clerk/Supabase), real DB (Postgres + Redis)
- [ ] Mobile app (React Native)
- [ ] Live streams, playlists, collections
- [ ] Institutional Sci-Hub / library integration (legal access)
- [ ] Offline mode, downloads

## Phase 4 — Moat
- [ ] Slop detection: downrank AI spam, clickbait
- [ ] Verified creator program
- [ ] Open API for educators
