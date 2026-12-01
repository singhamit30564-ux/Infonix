# Infonix Vision

> **Current status note:** This document describes the *full vision*. Some features
> are 🧪 demo/prototype today (AI Insights, video upload, the player) and 🚧 planned
> for the future. See the README "Implementation Status" section and
> `docs/ROADMAP.md` for the precise implemented-vs-demo-vs-planned breakdown.

## Problem
YouTube is great for entertainment but full of slop, clickbait, and misinformation. arXiv/Sci-Hub are great for research but boring and hard to discover. Shorts/Reels are addictive but empty.

**No platform combines watch + read + learn in one clean place.**

## Solution
Infonix = **Watch. Read. Spark. Understand.**

- Watch a video about black holes → instantly see the arXiv paper behind it → ask AI to explain it simply → save a 30-sec Spark to revise later.

## Users
- Students, researchers, curious learners (16–35)
- Creators who want to be taken seriously (not buried by spam)
- Anyone tired of YouTube slop

## Differentiators
1. **Paper-linked videos**: Every video can link to papers, datasets, citations.
2. **AI Insights with sources**: Summaries always show timestamps & paper sections.
3. **Sparks**: Short-form that teaches, not just entertains.
4. **Slop-free algorithm**: Quality signals > watch time. No outrage boost.

## Non-goals (v1)
- No piracy hosting. Sci-Hub integration = user-configured access to papers they legally have (institutional / open-access). We use legal APIs: arXiv, OpenAlex, Unpaywall, Semantic Scholar.
- No AI-generated content farms. AI assists, humans create.
