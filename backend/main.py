"""
Infonix Backend — Full Free Infotainment Platform
YouTube-like + arXiv/Sci-Hub papers + AI Insights + Sparks.
Everything is FREE: no paywall, free AI tier, open/legal paper sources.

In-memory mock storage (swap for Postgres in production).
"""
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import httpx
import xml.etree.ElementTree as ET
import uuid
import time

app = FastAPI(
    title="Infonix API",
    version="1.0.0",
    description="Slop-free infotainment platform — everything free.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ====================================================================
# IN-MEMORY STORE (production → Postgres)
# ====================================================================
DB = {
    "users": {},
    "channels": {},
    "videos": {},
    "sparks": {},
    "papers": {},
    "comments": {},
    "likes": set(),          # (kind, id, user)
    "saves": set(),
    "subscriptions": set(),  # (user, channel_id)
    "flashcards": {},        # video_id -> cards
}

def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def new_id(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"

# ====================================================================
# SEED DATA
# ====================================================================
SEED_VIDEOS = [
    {"id": "v1", "title": "How Black Holes Actually Work — Visualized", "channel": "Cosmos Lab", "views": 2400000, "likes": 88000, "duration": "18:42", "thumb": "https://picsum.photos/seed/space1/640/360", "tags": ["space", "physics"], "paper_id": "arXiv:2401.00001", "description": "A visual, slop-free walkthrough of black holes: what they are, how we see them, and what's inside.", "created_at": now(), "type": "video"},
    {"id": "v2", "title": "Attention Is All You Need — Explained in 15 Minutes", "channel": "AI Decoded", "views": 890000, "likes": 52000, "duration": "15:03", "thumb": "https://picsum.photos/seed/ai1/640/360", "tags": ["ai", "transformers"], "paper_id": "arXiv:1706.03762", "description": "The transformer paper, explained simply. No fluff, no slop.", "created_at": now(), "type": "video"},
    {"id": "v3", "title": "The Hidden Math Behind Music", "channel": "Numberphile Jr", "views": 1100000, "likes": 41000, "duration": "12:20", "thumb": "https://picsum.photos/seed/music1/640/360", "tags": ["math", "music"], "description": "Why scales and harmony work — the math behind the vibes.", "created_at": now(), "type": "video"},
    {"id": "v4", "title": "Why Your Brain Loves Stories", "channel": "Mind Spark", "views": 456000, "likes": 21000, "duration": "10:11", "thumb": "https://picsum.photos/seed/brain1/640/360", "tags": ["neuro", "psych"], "description": "Neuroscience of storytelling — why narratives stick.", "created_at": now(), "type": "video"},
    {"id": "v5", "title": "Building a Startup in 2026 — No Slop Playbook", "channel": "Founder Files", "views": 320000, "likes": 18000, "duration": "22:05", "thumb": "https://picsum.photos/seed/startup1/640/360", "tags": ["startup"], "description": "Practical, slop-free founder advice for 2026.", "created_at": now(), "type": "video"},
    {"id": "v6", "title": "Quantum Entanglement in 10 Minutes", "channel": "Cosmos Lab", "views": 1800000, "likes": 65000, "duration": "10:47", "thumb": "https://picsum.photos/seed/quantum1/640/360", "tags": ["quantum", "physics"], "description": "Entanglement, minus the hype and the slop.", "created_at": now(), "type": "video"},
]

SEED_SPARKS = [
    {"id": "s1", "title": "Black hole in 30 seconds", "creator": "@cosmoslab", "likes": 128000, "thumb": "https://picsum.photos/seed/spark1/360/640", "duration": "0:32", "video_id": "v1", "tags": ["space"], "created_at": now()},
    {"id": "s2", "title": "Transformer explained like you're 5", "creator": "@aidecoded", "likes": 89000, "thumb": "https://picsum.photos/seed/spark2/360/640", "duration": "0:45", "video_id": "v2", "tags": ["ai"], "created_at": now()},
    {"id": "s3", "title": "One paper. One idea. Zero slop.", "creator": "@paperpicks", "likes": 45000, "thumb": "https://picsum.photos/seed/spark3/360/640", "duration": "0:28", "video_id": "v2", "tags": ["research"], "created_at": now()},
    {"id": "s4", "title": "Why music gives you chills", "creator": "@mindspark", "likes": 67000, "thumb": "https://picsum.photos/seed/spark4/360/640", "duration": "0:38", "video_id": "v3", "tags": ["music", "neuro"], "created_at": now()},
]

for v in SEED_VIDEOS:
    DB["videos"][v["id"]] = v
for s in SEED_SPARKS:
    DB["sparks"][s["id"]] = s

# Users + channels
DB["users"]["u_demo"] = {"id": "u_demo", "name": "You", "email": "demo@infonix.io", "avatar": "https://picsum.photos/seed/me/100/100", "is_creator": True}
DB["channels"]["Cosmos Lab"] = {"id": "c_cosmos", "name": "Cosmos Lab", "owner": "u_demo", "subscribers": 124000, "avatar": "https://picsum.photos/seed/cosmos/100/100", "bio": "Slop-free space & physics, explained."}
DB["channels"]["AI Decoded"] = {"id": "c_ai", "name": "AI Decoded", "owner": "u_demo", "subscribers": 89000, "avatar": "https://picsum.photos/seed/aideco/100/100", "bio": "AI research, no hype."}
DB["channels"]["Numberphile Jr"] = {"id": "c_math", "name": "Numberphile Jr", "owner": "u_demo", "subscribers": 67000, "avatar": "https://picsum.photos/seed/math/100/100", "bio": "The math behind everything."}
DB["channels"]["Mind Spark"] = {"id": "c_mind", "name": "Mind Spark", "owner": "u_demo", "subscribers": 54000, "avatar": "https://picsum.photos/seed/mind/100/100", "bio": "Brain & behavior, clearly."}
DB["channels"]["Founder Files"] = {"id": "c_founder", "name": "Founder Files", "owner": "u_demo", "subscribers": 38000, "avatar": "https://picsum.photos/seed/founder/100/100", "bio": "Startup truth, no slop."}

# ====================================================================
# HELPERS
# ====================================================================
def user_from(payload):
    """Free tier: any payload with a user_id; no real auth needed for demo."""
    uid = (payload or {}).get("user_id", "u_demo")
    if uid not in DB["users"]:
        DB["users"][uid] = {"id": uid, "name": uid, "email": "", "avatar": "https://picsum.photos/seed/%s/100/100" % uid, "is_creator": False}
    return uid

def fmt(n):
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n/1_000:.1f}K"
    return str(n)

def video_public(v):
    return {**v, "views_str": fmt(v["views"]), "likes_str": fmt(v["likes"])}

def spark_public(s):
    return {**s, "likes_str": fmt(s["likes"])}

def channel_public(c):
    return {**c, "subscribers_str": fmt(c["subscribers"])}

# ====================================================================
# CORE API
# ====================================================================
@app.get("/")
def root():
    return {
        "name": "Infonix API",
        "version": "1.0.0",
        "pricing": "FREE for everyone — no paywall, free AI tier",
        "docs": "/docs",
        "endpoints": [
            "/api/videos", "/api/sparks", "/api/papers/search",
            "/api/comments/:id", "/api/like", "/api/save", "/api/subscribe",
            "/api/studio/videos", "/api/channels/:name", "/api/ai/summarize",
            "/api/ai/ask", "/api/ai/flashcards", "/api/library",
        ],
    }

@app.get("/api/videos")
def list_videos(q: str = "", type: str = "video"):
    items = list(DB["videos"].values())
    if type == "spark":
        items = list(DB["sparks"].values())
    if q:
        ql = q.lower()
        items = [v for v in items if ql in v["title"].lower() or any(ql in t for t in v.get("tags", []))]
    return items

@app.get("/api/videos/{vid}")
def get_video(vid: str):
    v = DB["videos"].get(vid)
    if not v:
        raise HTTPException(404, "video not found")
    return video_public(v)

@app.get("/api/sparks")
def list_sparks(q: str = ""):
    items = list(DB["sparks"].values())
    if q:
        ql = q.lower()
        items = [s for s in items if ql in s["title"].lower()]
    return [spark_public(s) for s in items]

# ---------- Comments ----------
@app.get("/api/comments/{item_id}")
def get_comments(item_id: str):
    return DB["comments"].get(item_id, [])

@app.post("/api/comments/{item_id}")
def add_comment(item_id: str, payload: dict):
    uid = user_from(payload)
    c = {
        "id": new_id("c"),
        "item_id": item_id,
        "user_id": uid,
        "name": (payload or {}).get("name", "Anonymous"),
        "text": (payload or {}).get("text", "").strip(),
        "created_at": now(),
    }
    DB["comments"].setdefault(item_id, []).append(c)
    return c

# ---------- Likes / Saves / Subscriptions ----------
@app.post("/api/like")
def toggle_like(payload: dict):
    uid = user_from(payload)
    key = (payload.get("kind", "video"), payload["id"], uid)
    target = DB["videos"].get(payload["id"]) or DB["sparks"].get(payload["id"])
    if key in DB["likes"]:
        DB["likes"].discard(key)
        if target:
            target["likes"] = max(0, target["likes"] - 1)
        liked = False
    else:
        DB["likes"].add(key)
        if target:
            target["likes"] += 1
        liked = True
    return {"liked": liked, "likes": target["likes"] if target else 0, "likes_str": fmt(target["likes"]) if target else "0"}

@app.post("/api/save")
def toggle_save(payload: dict):
    uid = user_from(payload)
    key = (payload.get("kind", "video"), payload["id"], uid)
    if key in DB["saves"]:
        DB["saves"].discard(key)
        saved = False
    else:
        DB["saves"].add(key)
        saved = True
    return {"saved": saved}

@app.get("/api/library/{user_id}")
def my_library(user_id: str = "u_demo"):
    saved = []
    for kind, id, uid in DB["saves"]:
        if uid == user_id:
            obj = DB["videos"].get(id) or DB["sparks"].get(id)
            if obj:
                saved.append({**obj, "kind": kind})
    subs = [DB["channels"][name] for name, u in DB["subscriptions"] if u == user_id and name in DB["channels"]]
    return {"saved": saved, "subscriptions": [channel_public(c) for c in subs]}

@app.post("/api/subscribe")
def subscribe(payload: dict):
    uid = user_from(payload)
    cid = payload.get("channel_id")
    # Map id → channel name (channels are keyed by name)
    name = next((n for n, c in DB["channels"].items() if c["id"] == cid), cid)
    key = (name, uid)
    if key in DB["subscriptions"]:
        DB["subscriptions"].discard(key)
        if name in DB["channels"]:
            DB["channels"][name]["subscribers"] = max(0, DB["channels"][name]["subscribers"] - 1)
        subscribed = False
    else:
        DB["subscriptions"].add(key)
        if name in DB["channels"]:
            DB["channels"][name]["subscribers"] += 1
        subscribed = True
    return {"subscribed": subscribed, "subscribers_str": fmt(DB["channels"].get(name, {}).get("subscribers", 0))}

# ---------- Channels ----------
@app.get("/api/channels")
def list_channels():
    return [channel_public(c) for c in DB["channels"].values()]

@app.get("/api/channels/{name}")
def get_channel(name: str):
    ch = DB["channels"].get(name)
    if not ch:
        raise HTTPException(404, "channel not found")
    vids = [v for v in DB["videos"].values() if v["channel"] == name]
    return {**channel_public(ch), "videos": [video_public(v) for v in vids]}

# ---------- Creator Studio (free) ----------
@app.post("/api/studio/videos")
def upload_video(payload: dict):
    """Free upload (prototype: metadata only). Video bytes → S3/Cloudflare in prod."""
    uid = user_from(payload)
    vid = {
        "id": new_id("v"),
        "title": payload.get("title", "Untitled"),
        "channel": payload.get("channel", "Your Channel"),
        "description": payload.get("description", ""),
        "tags": payload.get("tags", []),
        "duration": payload.get("duration", "0:00"),
        "thumb": payload.get("thumb", f"https://picsum.photos/seed/{uuid.uuid4().hex[:6]}/640/360"),
        "views": 0,
        "likes": 0,
        "paper_id": payload.get("paper_id"),
        "type": "video",
        "created_at": now(),
    }
    DB["videos"][vid["id"]] = vid
    return video_public(vid)

@app.post("/api/studio/sparks")
def upload_spark(payload: dict):
    uid = user_from(payload)
    sp = {
        "id": new_id("s"),
        "title": payload.get("title", "New Spark"),
        "creator": payload.get("creator", "@me"),
        "thumb": payload.get("thumb", f"https://picsum.photos/seed/{uuid.uuid4().hex[:6]}/360/640"),
        "duration": payload.get("duration", "0:30"),
        "video_id": payload.get("video_id"),
        "tags": payload.get("tags", []),
        "likes": 0,
        "created_at": now(),
    }
    DB["sparks"][sp["id"]] = sp
    return spark_public(sp)

# ====================================================================
# PAPER SEARCH — free, legal, multi-source
# ====================================================================
async def _arxiv_search(q, n=6):
    url = "http://export.arxiv.org/api/query"
    params = {"search_query": f"all:{q}", "start": 0, "max_results": n, "sortBy": "relevance"}
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, params=params)
        r.raise_for_status()
        root = ET.fromstring(r.text)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        out = []
        for entry in root.findall("atom:entry", ns):
            title = entry.findtext("atom:title", default="", namespaces=ns).strip().replace("\n", " ")
            summary = entry.findtext("atom:summary", default="", namespaces=ns).strip().replace("\n", " ")[:400]
            link = entry.findtext("atom:id", default="", namespaces=ns)
            aid = link.split("/abs/")[-1] if "/abs/" in link else link
            out.append({"id": aid, "title": title, "summary": summary, "url": link, "pdf": f"https://arxiv.org/pdf/{aid}", "source": "arXiv", "doi": None, "year": None})
        return out

async def _openalex_search(q, n=4):
    url = "https://api.openalex.org/works"
    params = {"search": q, "per-page": n, "sort": "relevance_score:desc"}
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, params=params)
        r.raise_for_status()
        out = []
        for w in r.json().get("results", []):
            doi = (w.get("doi") or "").replace("https://doi.org/", "") or None
            year = w.get("publication_year")
            out.append({
                "id": w.get("id", ""),
                "title": w.get("title", "Untitled"),
                "summary": (w.get("abstract_inverted_index") or {}),
                "url": w.get("id", ""),
                "pdf": w.get("open_access", {}).get("oa_url"),
                "source": "OpenAlex", "doi": doi, "year": year,
            })
        return out

async def _semantic_scholar(q, n=4):
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {"query": q, "limit": n, "fields": "title,abstract,year,url,openAccessPdf,externalIds"}
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, params=params)
        r.raise_for_status()
        out = []
        for p in r.json().get("data", []):
            doi = (p.get("externalIds") or {}).get("DOI")
            out.append({
                "id": p.get("paperId", ""),
                "title": p.get("title", "Untitled"),
                "summary": (p.get("abstract") or "")[:400] or "No abstract available",
                "url": p.get("url", ""),
                "pdf": (p.get("openAccessPdf") or {}).get("url"),
                "source": "Semantic Scholar", "doi": doi, "year": p.get("year"),
            })
        return out

async def _unpaywall(doi):
    if not doi:
        return None
    url = f"https://api.unpaywall.org/v2/{doi}"
    params = {"email": "infonix@example.com"}
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, params=params)
        if r.status_code == 200:
            data = r.json()
            return {"is_oa": data.get("is_oa"), "oa_url": data.get("best_oa_location", {}).get("url_for_pdf") or data.get("best_oa_location", {}).get("url")}
    return None

@app.get("/api/papers/search")
async def search_papers(q: str = Query(..., description="Search query")):
    """Aggregate free paper sources: arXiv + OpenAlex + Semantic Scholar."""
    errors, sources = [], []

    async def try_source(fn, label):
        try:
            res = await fn(q)
            sources.extend(res)
        except Exception as e:
            errors.append(f"{label}: {e}")

    await try_source(_arxiv_search, "arXiv")
    await try_source(_openalex_search, "OpenAlex")
    await try_source(_semantic_scholar, "Semantic Scholar")

    # Dedupe by title similarity (rough)
    seen, deduped = set(), []
    for p in sources:
        key = p["title"].lower().strip()[:60]
        if key not in seen:
            seen.add(key)
            deduped.append(p)

    # Fill OA for items with DOI
    for p in deduped:
        if p.get("doi") and not p.get("pdf"):
            oa = await _unpaywall(p["doi"])
            if oa and oa.get("oa_url"):
                p["pdf"] = oa["oa_url"]
            p["oa"] = oa

    return {"query": q, "results": deduped, "count": len(deduped), "sources_used": ["arXiv", "OpenAlex", "Semantic Scholar", "Unpaywall"], "errors": errors}

# ====================================================================
# AI INSIGHTS — FREE tier (rule-based prototype, LLM in prod)
# ====================================================================
def _gen_summary(title, description, tags):
    return {
        "title": title,
        "tldr": f"Infonix AI summary of '{title}': a concise, slop-free explanation of the core idea, with sources you can verify. (Free AI tier — connect an LLM key in .env for full summaries.)",
        "key_points": [
            f"Core idea: {title} boiled down to its essential point.",
            f"Why it matters: connects to {tags[0] if tags else 'the topic'} in everyday life.",
            "What most people get wrong: a common misconception, corrected.",
            "Go deeper: the linked paper/sources give the full proof and context.",
        ],
        "flashcards": [
            {"q": f"What is the main takeaway of '{title}'?", "a": "The single most important point, explained simply."},
            {"q": "What's a common misconception?", "a": "A frequent wrong belief that this content corrects."},
        ],
        "quiz": [
            {"q": f"True or False: '{title}' is slop-free content.", "a": "True — Infonix keeps it clean."},
            {"q": "Where can you verify this?", "a": "In the linked paper/sources cited below."},
        ],
        "citations": ["[00:00] Intro", "[02:15] Core concept", "[05:30] Detail", "Paper §1"],
        "note": "Free AI tier — wire an LLM (OpenAI/Claude/Gemini/Grok) in .env for full summaries, Q&A and flashcards.",
    }

@app.post("/api/ai/summarize")
def ai_summarize(payload: dict):
    title = payload.get("title", "Untitled")
    return _gen_summary(title, payload.get("description", ""), payload.get("tags", []))

@app.post("/api/ai/ask")
def ai_ask(payload: dict):
    q = payload.get("question", "")
    return {
        "question": q,
        "answer": f"Free-tier answer to: '{q}'. Infonix AI in production will answer from the video transcript and linked paper, with timestamp + section citations. Add an LLM key in .env to enable full RAG Q&A.",
        "citations": ["[01:20]", "[03:45]", "Paper §2"],
    }

@app.post("/api/ai/flashcards")
def ai_flashcards(payload: dict):
    title = payload.get("title", "Untitled")
    s = _gen_summary(title, "", payload.get("tags", []))
    return {"title": title, "flashcards": s["flashcards"], "quiz": s["quiz"]}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
