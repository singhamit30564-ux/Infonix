# Infonix Architecture

## High-Level
```
[React Frontend] <---> [FastAPI Backend] <---> [Postgres / Redis]
                           |                      |
                           +-> [arXiv / OpenAlex / Semantic Scholar / Unpaywall]
                           +-> [Video Storage (S3/Cloudflare Stream)]
                           +-> [LLM Service (summaries, Q&A)]
                           +-> [Whisper (transcripts)]
```

## Frontend
- React + Vite, Tailwind, React Router
- Pages: `/` (Home feed), `/watch/:id`, `/sparks`, `/papers`, `/paper/:id`, `/channel/:id`
- Components: `VideoCard`, `SparkPlayer`, `PaperCard`, `AIInsightsPanel`, `SearchBar`, `Sidebar`

## Backend (FastAPI)
- `/api/videos` — list, search, detail, upload
- `/api/sparks` — vertical feed, like, save
- `/api/papers/search` — proxy to arXiv + OpenAlex + Semantic Scholar, merged ranking
- `/api/papers/:id` — metadata, OA link (Unpaywall), PDF link (arXiv)
- `/api/ai/summarize` — video transcript or paper → TL;DR + key points + quiz
- `/api/ai/ask` — Q&A with citations
- `/api/auth` — Clerk/Supabase

## Data Model (simplified)
- `users`, `channels`, `videos`, `sparks`, `papers`, `paper_links`, `comments`, `likes`, `saves`, `ai_summaries`

## Paper Integration (Legal-first)
- arXiv API: `export.arxiv.org/api/query`
- Semantic Scholar Graph API
- OpenAlex API
- Unpaywall API for OA PDF
- Sci-Hub: **Optional, user-configured** — if user has institutional access, they can add their own source URL. Infonix does not host or scrape pirated PDFs. We show OA version first.

## AI Insights Pipeline
1. Get transcript (Whisper) or paper text (PDF parse)
2. Chunk + embed
3. LLM generates: TL;DR, key points, flashcards, quiz
4. Return with timestamps / page numbers for verification

## Video Pipeline
Upload → Transcode (HLS) → Thumbnail → Whisper transcript → AI summary → Publish
