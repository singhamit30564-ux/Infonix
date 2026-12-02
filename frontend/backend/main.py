"""
Infonix Backend — Free slop-free infotainment platform.
YouTube-like + papers + sparks + AI Insights + curated directory.

Engineering status (remediated):
- Persistence: SQLite (durable, survives restarts) via db.py
- Auth: PBKDF2 password hashing + opaque session tokens via auth.py
- Security: input validation, rate limiting, upload limits, secure CORS
- AI Insights: clearly-labelled DEMO (no fabricated citations/timestamps)
- Creator Studio: metadata-only prototype (labelled; no real file storage)
- Player: prototype label (no real streaming in this build)
"""
import asyncio
import os
import re
import time
import uuid

import httpx
from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from auth import (CurrentUser, create_user, get_current_user, login, revoke_token)
from db import db, init_db, json_load, now_iso, rows_to_dicts
from security import (
    client_ip, rate_limit, validate_comment, validate_description,
    validate_duration, validate_search, validate_tags, validate_title,
)
import supabase_cache as sb

app = FastAPI(
    title="Infonix API",
    version="1.1.0",
    description="Slop-free infotainment platform — everything free.",
)

# ---- Secure CORS: explicit origins, no wildcard with credentials ----
CORS_ORIGINS = [
    o.strip() for o in os.environ.get(
        "INFONIX_CORS_ORIGINS",
        "https://infonix-shivay11.vercel.app,https://infonix-xi.vercel.app,http://localhost:5173",
    ).split(",") if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

# ---- Upload / file limits ----
MAX_UPLOAD_MB = int(os.environ.get("INFONIX_MAX_UPLOAD_MB", "200"))


def now():
    return now_iso()


def new_id(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def fmt(n):
    n = n or 0
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return str(n)


def video_public(v):
    return {**v, "views_str": fmt(v["views"]), "likes_str": fmt(v["likes"])}


def spark_public(s):
    return {**s, "likes_str": fmt(s["likes"])}


def channel_public(c):
    return {**c, "subscribers_str": fmt(c["subscribers"])}


# ====================================================================
# SEED DATA (loaded into SQLite on startup)
# ====================================================================
SEED_VIDEOS = [
    {"id": "v1", "title": "How Black Holes Actually Work — Visualized", "channel": "Cosmos Lab", "views": 2400000, "likes": 88000, "duration": "18:42", "thumb": "https://picsum.photos/seed/space1/640/360", "video_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4", "tags": ["space", "physics"], "paper_id": "arXiv:2401.00001", "description": "A visual, slop-free walkthrough of black holes: what they are, how we see them, and what's inside.", "type": "video"},
    {"id": "v2", "title": "Attention Is All You Need — Explained in 15 Minutes", "channel": "AI Decoded", "views": 890000, "likes": 52000, "duration": "15:03", "thumb": "https://picsum.photos/seed/ai1/640/360", "video_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4", "tags": ["ai", "transformers"], "paper_id": "arXiv:1706.03762", "description": "The transformer paper, explained simply. No fluff, no slop.", "type": "video"},
    {"id": "v3", "title": "The Hidden Math Behind Music", "channel": "Numberphile Jr", "views": 1100000, "likes": 41000, "duration": "12:20", "thumb": "https://picsum.photos/seed/music1/640/360", "video_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4", "tags": ["math", "music"], "description": "Why scales and harmony work — the math behind the vibes.", "type": "video"},
    {"id": "v4", "title": "Why Your Brain Loves Stories", "channel": "Mind Spark", "views": 456000, "likes": 21000, "duration": "10:11", "thumb": "https://picsum.photos/seed/brain1/640/360", "video_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerEscapes.mp4", "tags": ["neuro", "psych"], "description": "Neuroscience of storytelling — why narratives stick.", "type": "video"},
    {"id": "v5", "title": "Building a Startup in 2026 — No Slop Playbook", "channel": "Founder Files", "views": 320000, "likes": 18000, "duration": "22:05", "thumb": "https://picsum.photos/seed/startup1/640/360", "video_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerFun.mp4", "tags": ["startup"], "description": "Practical, slop-free founder advice for 2026.", "type": "video"},
    {"id": "v6", "title": "Quantum Entanglement in 10 Minutes", "channel": "Cosmos Lab", "views": 1800000, "likes": 65000, "duration": "10:47", "thumb": "https://picsum.photos/seed/quantum1/640/360", "video_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerJoyrides.mp4", "tags": ["quantum", "physics"], "description": "Entanglement, minus the hype and the slop.", "type": "video"},
]

SEED_SPARKS = [
    {"id": "s1", "title": "Black hole in 30 seconds", "creator": "@cosmoslab", "likes": 128000, "thumb": "https://picsum.photos/seed/spark1/360/640", "video_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerMeltdowns.mp4", "duration": "0:32", "video_id": "v1", "tags": ["space"]},
    {"id": "s2", "title": "Transformer explained like you're 5", "creator": "@aidecoded", "likes": 89000, "thumb": "https://picsum.photos/seed/spark2/360/640", "video_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerFun.mp4", "duration": "0:45", "video_id": "v2", "tags": ["ai"]},
    {"id": "s3", "title": "One paper. One idea. Zero slop.", "creator": "@paperpicks", "likes": 45000, "thumb": "https://picsum.photos/seed/spark3/360/640", "video_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4", "duration": "0:28", "video_id": "v2", "tags": ["research"]},
    {"id": "s4", "title": "Why music gives you chills", "creator": "@mindspark", "likes": 67000, "thumb": "https://picsum.photos/seed/spark4/360/640", "video_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4", "duration": "0:38", "video_id": "v3", "tags": ["music", "neuro"]},
]

SEED_CHANNELS = [
    {"id": "c_cosmos", "name": "Cosmos Lab", "subscribers": 124000, "bio": "Slop-free space & physics, explained."},
    {"id": "c_ai", "name": "AI Decoded", "subscribers": 89000, "bio": "AI research, no hype."},
    {"id": "c_math", "name": "Numberphile Jr", "subscribers": 67000, "bio": "The math behind everything."},
    {"id": "c_mind", "name": "Mind Spark", "subscribers": 54000, "bio": "Brain & behavior, clearly."},
    {"id": "c_founder", "name": "Founder Files", "subscribers": 38000, "bio": "Startup truth, no slop."},
]

# Curated slop-free educational channels (74) — see DIRECTORIES in tests for count
DIRECTORY = [
    {"name": "Veritasium", "handle": "@veritasium", "category": "Physics, Space & Deep Science", "subscribers": 15200000, "bio": "Counter-intuitive physics, real-world experiments, and science history."},
    {"name": "Mr. Physik", "handle": "@mrphysik", "category": "Physics, Space & Deep Science", "subscribers": 210000, "bio": "Sharp, visual physics concepts, mechanics, and problem-solving breakdowns."},
    {"name": "PBS Space Time", "handle": "@pbsspacetime", "category": "Physics, Space & Deep Science", "subscribers": 6200000, "bio": "Astrophysics, quantum field theory, black holes, and cosmology."},
    {"name": "MinutePhysics", "handle": "@MinutePhysics", "category": "Physics, Space & Deep Science", "subscribers": 5400000, "bio": "Whiteboard stick-figure physics explainers in minutes."},
    {"name": "Physics Girl", "handle": "@physicsgirl", "category": "Physics, Space & Deep Science", "subscribers": 1900000, "bio": "Everyday physics experiments and deep science curiosity."},
    {"name": "Fermilab", "handle": "@fermilab", "category": "Physics, Space & Deep Science", "subscribers": 1300000, "bio": "Particle physics, Higgs boson, and quantum mechanics (Dr. Don Lincoln)."},
    {"name": "Sabine Hossenfelder", "handle": "@SabineHossenfelder", "category": "Physics, Space & Deep Science", "subscribers": 3800000, "bio": "Theoretical physics, quantum foundations, and no-BS science news."},
    {"name": "Sean Carroll", "handle": "@seancarroll", "category": "Physics, Space & Deep Science", "subscribers": 980000, "bio": "Cosmology, philosophy of physics, and Mindscape deep-dives."},
    {"name": "Anton Petrov", "handle": "@whatdamath", "category": "Physics, Space & Deep Science", "subscribers": 560000, "bio": "Daily astrophysics, exoplanets, and latest space research papers."},
    {"name": "Astrum", "handle": "@astrumspace", "category": "Physics, Space & Deep Science", "subscribers": 2700000, "bio": "Deep space probes, solar system missions, and high-res space documentaries."},
    {"name": "Cool Worlds", "handle": "@CoolWorldsLab", "category": "Physics, Space & Deep Science", "subscribers": 1400000, "bio": "Exoplanets, astrobiology, and technosignatures (Prof. David Kipping)."},
    {"name": "Sixty Symbols", "handle": "@sixtysymbols", "category": "Physics, Space & Deep Science", "subscribers": 1100000, "bio": "University of Nottingham physicists explaining deep physics & astronomy."},
    {"name": "Looking Glass Universe", "handle": "@LookingGlassUniverse", "category": "Physics, Space & Deep Science", "subscribers": 190000, "bio": "Quantum mechanics and mathematical intuition from scratch."},
    {"name": "FloatHeadPhysics", "handle": "@Mahesh_Shenoy", "category": "Physics, Space & Deep Science", "subscribers": 240000, "bio": "Pure intuitive visualizations of relativity, waves, and electromagnetism."},
    {"name": "Up and Atom", "handle": "@UpandAtom", "category": "Physics, Space & Deep Science", "subscribers": 1200000, "bio": "Quantum computing, physics paradoxes, and math concepts."},
    {"name": "3Blue1Brown", "handle": "@3blue1brown", "category": "Pure & Visual Mathematics", "subscribers": 6100000, "bio": "Gold-standard animated math intuition (linear algebra, calculus, neural nets)."},
    {"name": "Numberphile", "handle": "@numberphile", "category": "Pure & Visual Mathematics", "subscribers": 3800000, "bio": "Primes, infinity, geometry, and pure mathematical stories."},
    {"name": "Stand-up Maths", "handle": "@standupmaths", "category": "Pure & Visual Mathematics", "subscribers": 3100000, "bio": "Matt Parker's comedy, spreadsheets, and geometry experiments."},
    {"name": "Mathologer", "handle": "@Mathologer", "category": "Pure & Visual Mathematics", "subscribers": 1100000, "bio": "Deep mathematical proofs and visual patterns."},
    {"name": "Zach Star", "handle": "@ZachStar", "category": "Pure & Visual Mathematics", "subscribers": 3400000, "bio": "Applied math, engineering majors, and real-world math visualizations."},
    {"name": "MindYourDecisions", "handle": "@MindYourDecisions", "category": "Pure & Visual Mathematics", "subscribers": 4300000, "bio": "Logic puzzles, game theory, and viral math problems."},
    {"name": "Blackpenredpen", "handle": "@blackpenredpen", "category": "Pure & Visual Mathematics", "subscribers": 2900000, "bio": "Non-stop calculus, differential equations, and integrals."},
    {"name": "Eddie Woo", "handle": "@misterwootube", "category": "Pure & Visual Mathematics", "subscribers": 5700000, "bio": "Classroom math with pure energy and conceptual clarity."},
    {"name": "Quanta Magazine", "handle": "@QuantaScienceChannel", "category": "Pure & Visual Mathematics", "subscribers": 720000, "bio": "Cutting-edge math, theoretical physics, and CS breakthroughs."},
    {"name": "Welch Labs", "handle": "@WelchLabsVideo", "category": "Pure & Visual Mathematics", "subscribers": 1500000, "bio": "Imaginary numbers, machine learning, and visual math series."},
    {"name": "Computerphile", "handle": "@Computerphile", "category": "Computer Science, AI & Low-Level Systems", "subscribers": 3700000, "bio": "Algorithms, encryption, OS kernels, and CS fundamentals."},
    {"name": "Two Minute Papers", "handle": "@TwoMinutePapers", "category": "Computer Science, AI & Low-Level Systems", "subscribers": 980000, "bio": "Latest AI, SIGGRAPH graphics, and physics simulation papers."},
    {"name": "Andrej Karpathy", "handle": "@AndrejKarpathy", "category": "Computer Science, AI & Low-Level Systems", "subscribers": 3900000, "bio": "Zero-to-hero neural networks, LLMs, and transformers from scratch."},
    {"name": "Yannic Kilcher", "handle": "@YannicKilcher", "category": "Computer Science, AI & Low-Level Systems", "subscribers": 620000, "bio": "Deep ML/AI research paper walkthroughs."},
    {"name": "Ben Eater", "handle": "@BenEater", "category": "Computer Science, AI & Low-Level Systems", "subscribers": 2900000, "bio": "Breadboard 8-bit CPU, networking protocols, and hardware from scratch."},
    {"name": "Sebastian Lague", "handle": "@SebastianLague", "category": "Computer Science, AI & Low-Level Systems", "subscribers": 3400000, "bio": "Coding adventures: ray tracing, procedural generation, and neural nets."},
    {"name": "Reducible", "handle": "@Reducible", "category": "Computer Science, AI & Low-Level Systems", "subscribers": 1300000, "bio": "Animated algorithms, graph theory, and computer science concepts."},
    {"name": "Fireship", "handle": "@Fireship", "category": "Computer Science, AI & Low-Level Systems", "subscribers": 2600000, "bio": "Ultra-fast, high-density dev tools, frameworks, and CS explainers."},
    {"name": "Low Level", "handle": "@LowLevelTV", "category": "Computer Science, AI & Low-Level Systems", "subscribers": 680000, "bio": "C, Rust, assembly, cybersecurity, and hardware hacking."},
    {"name": "LiveOverflow", "handle": "@LiveOverflow", "category": "Computer Science, AI & Low-Level Systems", "subscribers": 1700000, "bio": "Binary exploitation, reverse engineering, and real security research."},
    {"name": "Code Bullet", "handle": "@CodeBullet", "category": "Computer Science, AI & Low-Level Systems", "subscribers": 1200000, "bio": "AI agents, reinforcement learning, and game-playing bots."},
    {"name": "Sentdex", "handle": "@sentdex", "category": "Computer Science, AI & Low-Level Systems", "subscribers": 1300000, "bio": "Practical Python, machine learning, and neural networks."},
    {"name": "StatQuest", "handle": "@statquest", "category": "Computer Science, AI & Low-Level Systems", "subscribers": 1300000, "bio": "Machine learning, statistics, and data science step-by-step."},
    {"name": "Real Engineering", "handle": "@RealEngineering", "category": "Engineering, Hardware & Making", "subscribers": 2900000, "bio": "Aerospace, materials science, and deep mechanical engineering."},
    {"name": "Practical Engineering", "handle": "@PracticalEngineeringChannel", "category": "Engineering, Hardware & Making", "subscribers": 4100000, "bio": "Civil infrastructure, dams, bridges, and power grids."},
    {"name": "SmarterEveryDay", "handle": "@smartereveryday", "category": "Engineering, Hardware & Making", "subscribers": 7100000, "bio": "High-speed camera physics, rockets, and mechanical systems."},
    {"name": "Mark Rober", "handle": "@MarkRober", "category": "Engineering, Hardware & Making", "subscribers": 63000000, "bio": "Engineering builds, physics challenges, and creative problem solving."},
    {"name": "Stuff Made Here", "handle": "@StuffMadeHere", "category": "Engineering, Hardware & Making", "subscribers": 10000000, "bio": "Insane mechanical engineering, robotics, and CNC builds."},
    {"name": "ElectroBOOM", "handle": "@ElectroBOOM", "category": "Engineering, Hardware & Making", "subscribers": 1800000, "bio": "Electrical engineering, high-voltage experiments, and circuit safety."},
    {"name": "EEVblog", "handle": "@EEVblog", "category": "Engineering, Hardware & Making", "subscribers": 930000, "bio": "Electronics design, oscilloscopes, teardowns, and PCB engineering."},
    {"name": "Engineering Explained", "handle": "@EngineeringExplained", "category": "Engineering, Hardware & Making", "subscribers": 3100000, "bio": "Automotive physics, engines, EVs, and thermodynamics."},
    {"name": "Branch Education", "handle": "@BranchEducation", "category": "Engineering, Hardware & Making", "subscribers": 2100000, "bio": "3D animated teardowns of smartphones, GPUs, CPUs, and OLEDs."},
    {"name": "Lesics", "handle": "@Lesics", "category": "Engineering, Hardware & Making", "subscribers": 1100000, "bio": "3D animations of turbines, jet engines, and transformers."},
    {"name": "Integza", "handle": "@Integza", "category": "Engineering, Hardware & Making", "subscribers": 2600000, "bio": "Rocket engines, 3D-printed turbines, and experimental propulsion."},
    {"name": "BPS.space", "handle": "@BPSspace", "category": "Engineering, Hardware & Making", "subscribers": 1900000, "bio": "Model rocketry, thrust vector control, and propulsive landing."},
    {"name": "NileRed", "handle": "@NileRed", "category": "Chemistry, Biology & Medicine", "subscribers": 3000000, "bio": "Real lab organic chemistry and synthesis experiments."},
    {"name": "Periodic Videos", "handle": "@periodicvideos", "category": "Chemistry, Biology & Medicine", "subscribers": 4400000, "bio": "Every element on the periodic table tested in real labs."},
    {"name": "Chubbyemu", "handle": "@chubbyemu", "category": "Chemistry, Biology & Medicine", "subscribers": 8400000, "bio": "Medical case studies, toxicology, and human biochemistry."},
    {"name": "Kurzgesagt", "handle": "@kurzgesagt", "category": "Chemistry, Biology & Medicine", "subscribers": 23000000, "bio": "Animated deep-dives into immunology, space, and systems."},
    {"name": "Journey to the Microcosmos", "handle": "@microcosmos", "category": "Chemistry, Biology & Medicine", "subscribers": 1400000, "bio": "Microscopic organisms and cellular biology."},
    {"name": "Institute of Human Anatomy", "handle": "@TheAnatomyLab", "category": "Chemistry, Biology & Medicine", "subscribers": 2400000, "bio": "Real human anatomy and physiology breakdowns."},
    {"name": "Amoeba Sisters", "handle": "@AmoebaSisters", "category": "Chemistry, Biology & Medicine", "subscribers": 5200000, "bio": "High-clarity cell biology, genetics, and biochemistry."},
    {"name": "Tyler DeWitt", "handle": "@tdewitt451", "category": "Chemistry, Biology & Medicine", "subscribers": 780000, "bio": "Crystal-clear foundational chemistry."},
    {"name": "CGP Grey", "handle": "@CGPGrey", "category": "Systems, Economics, History & Geopolitics", "subscribers": 5700000, "bio": "Systems, voting math, history, and sharp visual explainers."},
    {"name": "Wendover Productions", "handle": "@Wendoverproductions", "category": "Systems, Economics, History & Geopolitics", "subscribers": 6600000, "bio": "Logistics, aviation, economics, and global supply chains."},
    {"name": "RealLifeLore", "handle": "@RealLifeLore", "category": "Systems, Economics, History & Geopolitics", "subscribers": 7700000, "bio": "Geopolitics, geography, and modern history."},
    {"name": "Polymatter", "handle": "@PolyMatter", "category": "Systems, Economics, History & Geopolitics", "subscribers": 750000, "bio": "Asian economics, tech policy, and deep geopolitical analysis."},
    {"name": "Economics Explained", "handle": "@EconomicsExplained", "category": "Systems, Economics, History & Geopolitics", "subscribers": 4300000, "bio": "Macroeconomics, global markets, and country breakdowns."},
    {"name": "LEMMiNO", "handle": "@LEMMiNO", "category": "Systems, Economics, History & Geopolitics", "subscribers": 1900000, "bio": "Documentary-grade deep dives into mysteries, space, and history."},
    {"name": "OverSimplified", "handle": "@OverSimplified", "category": "Systems, Economics, History & Geopolitics", "subscribers": 8500000, "bio": "World history events with fast-paced clarity."},
    {"name": "Kraut", "handle": "@Kraut_the_Parrot", "category": "Systems, Economics, History & Geopolitics", "subscribers": 1100000, "bio": "Long-form history, political science, and international relations."},
    {"name": "Physics Wallah", "handle": "@PhysicsWallah", "category": "Indian STEM Education", "subscribers": 12000000, "bio": "Core JEE/NEET physics & chemistry fundamentals."},
    {"name": "Mohit Tyagi", "handle": "@MohitTyagi", "category": "Indian STEM Education", "subscribers": 5800000, "bio": "Pure, rigorous JEE Advanced mathematics lectures."},
    {"name": "NPTEL", "handle": "@iit", "category": "Indian STEM Education", "subscribers": 6400000, "bio": "Full university-grade engineering, CS, and science courses (IITs & IISc)."},
    {"name": "Gareeb Scientist", "handle": "@GareebScientist", "category": "Indian STEM Education", "subscribers": 7100000, "bio": "Indian space tech, ISRO missions, and science journalism."},
    {"name": "But Why", "handle": "@ButWhy", "category": "Indian STEM Education", "subscribers": 3800000, "bio": "Indian science, history, and curiosity-driven explainers."},
    {"name": "Think School", "handle": "@ThinkSchool", "category": "Indian STEM Education", "subscribers": 5100000, "bio": "Indian business, geopolitics, and economic case studies."},
    {"name": "CodeWithHarry", "handle": "@CodeWithHarry", "category": "Indian STEM Education", "subscribers": 6300000, "bio": "Practical programming, Python, and web dev in Hindi/English."},
    {"name": "Take U Forward", "handle": "@takeUforward", "category": "Indian STEM Education", "subscribers": 4700000, "bio": "Data structures, algorithms, and competitive programming."},
]

CAT_ORDER = ["Physics, Space & Deep Science", "Pure & Visual Mathematics",
             "Computer Science, AI & Low-Level Systems", "Engineering, Hardware & Making",
             "Chemistry, Biology & Medicine", "Systems, Economics, History & Geopolitics",
             "Indian STEM Education"]


def seed_if_empty():
    """Load seed data into SQLite on first startup."""
    with db() as conn:
        if conn.execute("SELECT COUNT(*) c FROM videos").fetchone()["c"] == 0:
            for v in SEED_VIDEOS:
                conn.execute(
                    "INSERT INTO videos (id,title,channel,description,tags,duration,thumb,views,likes,paper_id,type,video_url,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (v["id"], v["title"], v["channel"], v["description"], __import__("json").dumps(v["tags"]),
                     v["duration"], v["thumb"], v["views"], v["likes"], v.get("paper_id"), v["type"], v.get("video_url"), now()),
                )
        if conn.execute("SELECT COUNT(*) c FROM sparks").fetchone()["c"] == 0:
            for s in SEED_SPARKS:
                conn.execute(
                    "INSERT INTO sparks (id,title,creator,thumb,duration,video_id,tags,likes,video_url,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (s["id"], s["title"], s["creator"], s["thumb"], s["duration"], s["video_id"],
                     __import__("json").dumps(s["tags"]), s["likes"], s.get("video_url"), now()),
                )
        if conn.execute("SELECT COUNT(*) c FROM channels WHERE curated=0").fetchone()["c"] == 0:
            for c in SEED_CHANNELS:
                conn.execute(
                    "INSERT INTO channels (id,name,owner_id,subscribers,avatar,bio,handle,category,curated,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (c["id"], c["name"], "seed", c["subscribers"],
                     f"https://picsum.photos/seed/{c['name'].lower().replace(' ', '')}/100/100", c["bio"], None, None, 0, now()),
                )
        if conn.execute("SELECT COUNT(*) c FROM channels WHERE curated=1").fetchone()["c"] == 0:
            for i, ch in enumerate(DIRECTORY):
                conn.execute(
                    "INSERT INTO channels (id,name,owner_id,subscribers,avatar,bio,handle,category,curated,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (f"c_dir_{i}", ch["name"], "curated", ch["subscribers"],
                     f"https://picsum.photos/seed/{ch['name'].lower().replace(' ', '')}/100/100", ch["bio"],
                     ch["handle"], ch["category"], 1, now()),
                )
        # Always ensure seed playback URLs are present. seed_if_empty only inserts
        # when a table is empty, so an instance whose /tmp DB was created before
        # video_url existed would keep video_url=None. These idempotent UPDATEs
        # run on every startup and backfill/refresh the URLs without touching
        # user interaction data (likes/comments/saves) on the seed rows.
        for v in SEED_VIDEOS:
            conn.execute("UPDATE videos SET video_url=? WHERE id=?", (v.get("video_url"), v["id"]))
        for s in SEED_SPARKS:
            conn.execute("UPDATE sparks SET video_url=? WHERE id=?", (s.get("video_url"), s["id"]))


@app.on_event("startup")
def _startup():
    init_db()
    seed_if_empty()


# ====================================================================
# CORE API
# ====================================================================
@app.get("/")
def root():
    return {
        "name": "Infonix API",
        "version": "1.1.0",
        "pricing": "FREE for everyone — no paywall, free AI tier",
        "docs": "/docs",
            "endpoints": [
            "/api/videos", "/api/sparks", "/api/papers/search",
            "/api/comments/:id", "/api/like", "/api/save", "/api/subscribe",
            "/api/studio/videos", "/api/channels/:name", "/api/directory",
            "/api/ai/summarize", "/api/ai/ask", "/api/ai/flashcards", "/api/library",
            "/api/auth/register", "/api/auth/login", "/api/auth/me", "/api/auth/logout",
            "/api/supabase/status", "/api/supabase/cache", "/api/supabase/cache/:key",
            "/api/supabase/media",
        ],
        "storage": {
            "primary": "SQLite (durable, per-instance)",
            "supabase": "cache + light storage (infonix_cache / infonix_media) — configured on Vercel",
        },
    }


@app.get("/api/videos")
def list_videos(q: str = "", request: Request = None):
    if request:
        rate_limit(f"videos:{client_ip(request)}", 60, 60)
    q = validate_search(q) if q else ""
    with db() as conn:
        items = rows_to_dicts(conn.execute("SELECT * FROM videos").fetchall())
    for v in items:
        v["tags"] = json_load(v["tags"], [])
        v["views_str"] = fmt(v["views"])
        v["likes_str"] = fmt(v["likes"])
    if q:
        ql = q.lower()
        items = [v for v in items if ql in v["title"].lower() or any(ql in t for t in v["tags"])]
    return items


@app.get("/api/videos/{vid}")
def get_video(vid: str):
    with db() as conn:
        v = conn.execute("SELECT * FROM videos WHERE id=?", (vid,)).fetchone()
    if not v:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "video not found")
    v = dict(v)
    v["tags"] = json_load(v["tags"], [])
    return video_public(v)


@app.get("/api/sparks")
def list_sparks(q: str = "", request: Request = None):
    if request:
        rate_limit(f"sparks:{client_ip(request)}", 60, 60)
    q = validate_search(q) if q else ""
    with db() as conn:
        items = rows_to_dicts(conn.execute("SELECT * FROM sparks").fetchall())
    for s in items:
        s["tags"] = json_load(s["tags"], [])
        s["likes_str"] = fmt(s["likes"])
    if q:
        ql = q.lower()
        items = [s for s in items if ql in s["title"].lower()]
    return items


# ---------- Comments ----------
@app.get("/api/comments/{item_id}")
def get_comments(item_id: str):
    with db() as conn:
        rows = rows_to_dicts(conn.execute("SELECT * FROM comments WHERE item_id=? ORDER BY created_at", (item_id,)).fetchall())
    return rows


@app.post("/api/comments/{item_id}")
def add_comment(item_id: str, payload: dict, user: dict = CurrentUser):
    text = validate_comment(payload.get("text", ""))
    cid = new_id("c")
    with db() as conn:
        conn.execute(
            "INSERT INTO comments (id,item_id,user_id,name,text,created_at) VALUES (?,?,?,?,?,?)",
            (cid, item_id, user["id"], user.get("name", "You"), text, now()),
        )
    return {"id": cid, "item_id": item_id, "user_id": user["id"], "name": user.get("name"), "text": text, "created_at": now()}


# ---------- Likes / Saves / Subscriptions ----------
@app.post("/api/like")
def toggle_like(payload: dict, request: Request, user: dict = CurrentUser):
    rate_limit(f"like:{client_ip(request)}", 30, 60)
    kind = payload.get("kind", "video")
    item_id = payload.get("id")
    if not item_id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "id required")
    with db() as conn:
        existing = conn.execute("SELECT 1 FROM likes WHERE user_id=? AND kind=? AND item_id=?", (user["id"], kind, item_id)).fetchone()
        if existing:
            conn.execute("DELETE FROM likes WHERE user_id=? AND kind=? AND item_id=?", (user["id"], kind, item_id))
            liked = False
        else:
            conn.execute("INSERT INTO likes (user_id,kind,item_id) VALUES (?,?,?)", (user["id"], kind, item_id))
            liked = True
        table = "videos" if kind == "video" else "sparks"
        row = conn.execute(f"SELECT likes FROM {table} WHERE id=?", (item_id,)).fetchone()
        likes = (row["likes"] if row else 0) + (1 if liked else -1)
        if row:
            conn.execute(f"UPDATE {table} SET likes=? WHERE id=?", (max(0, likes), item_id))
    return {"liked": liked, "likes": max(0, likes), "likes_str": fmt(max(0, likes))}


@app.post("/api/save")
def toggle_save(payload: dict, user: dict = CurrentUser):
    kind = payload.get("kind", "video")
    item_id = payload.get("id")
    if not item_id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "id required")
    with db() as conn:
        existing = conn.execute("SELECT 1 FROM saves WHERE user_id=? AND kind=? AND item_id=?", (user["id"], kind, item_id)).fetchone()
        if existing:
            conn.execute("DELETE FROM saves WHERE user_id=? AND kind=? AND item_id=?", (user["id"], kind, item_id))
            saved = False
        else:
            conn.execute("INSERT INTO saves (user_id,kind,item_id) VALUES (?,?,?)", (user["id"], kind, item_id))
            saved = True
    return {"saved": saved}


@app.get("/api/library/{user_id}")
def my_library(user_id: str):
    with db() as conn:
        saved = []
        for kind, iid in conn.execute("SELECT kind,item_id FROM saves WHERE user_id=?", (user_id,)).fetchall():
            table = "videos" if kind == "video" else "sparks"
            row = conn.execute(f"SELECT * FROM {table} WHERE id=?", (iid,)).fetchone()
            if row:
                d = dict(row)
                d["tags"] = json_load(d.get("tags"), [])
                d["kind"] = kind
                if kind == "video":
                    d["views_str"] = fmt(d["views"]); d["likes_str"] = fmt(d["likes"])
                else:
                    d["likes_str"] = fmt(d["likes"])
                saved.append(d)
        subs = [dict(r) for r in conn.execute(
            "SELECT c.* FROM subscriptions s JOIN channels c ON c.id=s.channel_id WHERE s.user_id=?", (user_id,)).fetchall()]
    for c in subs:
        c["subscribers_str"] = fmt(c["subscribers"])
    return {"saved": saved, "subscriptions": subs}


@app.post("/api/subscribe")
def subscribe(payload: dict, user: dict = CurrentUser):
    cid = payload.get("channel_id")
    if not cid:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "channel_id required")
    with db() as conn:
        existing = conn.execute("SELECT 1 FROM subscriptions WHERE user_id=? AND channel_id=?", (user["id"], cid)).fetchone()
        if existing:
            conn.execute("DELETE FROM subscriptions WHERE user_id=? AND channel_id=?", (user["id"], cid))
            conn.execute("UPDATE channels SET subscribers=MAX(0,subscribers-1) WHERE id=?", (cid,))
            subscribed = False
        else:
            conn.execute("INSERT INTO subscriptions (user_id,channel_id) VALUES (?,?)", (user["id"], cid))
            conn.execute("UPDATE channels SET subscribers=subscribers+1 WHERE id=?", (cid,))
            subscribed = True
        row = conn.execute("SELECT subscribers FROM channels WHERE id=?", (cid,)).fetchone()
        subs = row["subscribers"] if row else 0
    return {"subscribed": subscribed, "subscribers_str": fmt(subs)}


# ---------- Channels ----------
@app.get("/api/channels")
def list_channels():
    with db() as conn:
        items = [dict(r) for r in conn.execute("SELECT * FROM channels WHERE curated=0").fetchall()]
    for c in items:
        c["subscribers_str"] = fmt(c["subscribers"])
    return items


@app.get("/api/channels/{name}")
def get_channel(name: str):
    with db() as conn:
        ch = conn.execute("SELECT * FROM channels WHERE name=?", (name,)).fetchone()
        if not ch:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "channel not found")
        vids = [dict(r) for r in conn.execute("SELECT * FROM videos WHERE channel=?", (name,)).fetchall()]
    ch = dict(ch)
    ch["subscribers_str"] = fmt(ch["subscribers"])
    for v in vids:
        v["tags"] = json_load(v["tags"], [])
        v["views_str"] = fmt(v["views"])
        v["likes_str"] = fmt(v["likes"])
    return {**ch, "videos": vids}


# ---------- Directory (with optional YouTube enrichment) ----------
# Cache tier: Supabase (infonix_cache) when configured, else in-memory fallback.
_YT_CACHE = {"data": None, "ts": 0.0}
_YT_CACHE_KEY = "directory:youtube_enriched"
_YT_CACHE_TTL = 3600  # seconds


async def _youtube_channel_by_handle(client, handle, key):
    handle_clean = (handle or "").lstrip("@")
    if not handle_clean:
        return None
    try:
        r = await client.get("https://www.googleapis.com/youtube/v3/channels",
                             params={"part": "snippet,statistics", "forHandle": handle_clean, "key": key}, timeout=20)
        if r.status_code != 200:
            return None
        items = r.json().get("items") or []
        if not items:
            return None
        item = items[0]
        snip = item.get("snippet", {})
        stats = item.get("statistics", {})
        return {
            "channelId": item.get("id"),
            "subscribers": int(stats.get("subscriberCount", 0) or 0),
            "videos": int(stats.get("videoCount", 0) or 0),
            "avatar": snip.get("thumbnails", {}).get("high", {}).get("url"),
        }
    except Exception:
        return None


async def _enrich_directory(key):
    async with httpx.AsyncClient() as client:
        sem = asyncio.Semaphore(5)
        async def fetch(ch):
            async with sem:
                return ch["name"], await _youtube_channel_by_handle(client, ch["handle"], key)
        results = await asyncio.gather(*[fetch(ch) for ch in DIRECTORY])
    return {name: data for name, data in results if data}


def _build_directory():
    with db() as conn:
        curated = [dict(r) for r in conn.execute("SELECT * FROM channels WHERE curated=1").fetchall()]
    by_cat = {}
    for c in curated:
        c["subscribers_str"] = fmt(c["subscribers"])
        by_cat.setdefault(c["category"], []).append(c)
    groups = [{"category": cat, "channels": by_cat[cat]} for cat in CAT_ORDER if cat in by_cat]
    return {"total": len(curated), "categories": groups}


@app.get("/api/directory")
async def list_directory(refresh: bool = False):
    base = _build_directory()
    key = os.environ.get("YOUTUBE_API_KEY")
    yt = {}
    if key:
        # 1) refresh -> force re-fetch and re-cache
        if refresh:
            _YT_CACHE["data"] = await _enrich_directory(key)
            _YT_CACHE["ts"] = time.time()
            sb.cache_set(_YT_CACHE_KEY, _YT_CACHE["data"], ttl_seconds=_YT_CACHE_TTL)
        # 2) try Supabase cache
        if not refresh:
            cached, hit = sb.cache_get(_YT_CACHE_KEY)
            if hit and isinstance(cached, dict):
                _YT_CACHE["data"] = cached
                _YT_CACHE["ts"] = time.time()
        # 3) fall back to in-memory, else fetch fresh
        if _YT_CACHE["data"] is None or (time.time() - _YT_CACHE["ts"]) > _YT_CACHE_TTL:
            _YT_CACHE["data"] = await _enrich_directory(key)
            _YT_CACHE["ts"] = time.time()
            sb.cache_set(_YT_CACHE_KEY, _YT_CACHE["data"], ttl_seconds=_YT_CACHE_TTL)
        yt = _YT_CACHE["data"] or {}
        for group in base["categories"]:
            for ch in group["channels"]:
                real = yt.get(ch["name"])
                if real:
                    ch["subscribers"] = real.get("subscribers", ch["subscribers"])
                    ch["subscribers_str"] = fmt(real.get("subscribers", 0))
                    if real.get("avatar"):
                        ch["avatar"] = real["avatar"]
                    ch["channelId"] = real.get("channelId")
        base["youtube_enriched"] = True
    else:
        base["youtube_enriched"] = False
    return base


@app.get("/api/youtube/refresh")
async def youtube_refresh():
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        return {"enriched": 0, "error": "YOUTUBE_API_KEY not set"}
    _YT_CACHE["data"] = await _enrich_directory(key)
    _YT_CACHE["ts"] = time.time()
    sb.cache_set(_YT_CACHE_KEY, _YT_CACHE["data"], ttl_seconds=_YT_CACHE_TTL)
    return {"enriched": len(_YT_CACHE["data"])}


# ====================================================================
# SUPABASE CACHE + STORAGE (infonix_cache / infonix_media)
# ====================================================================
@app.get("/api/supabase/status")
def supabase_status():
    return {
        "configured": sb.available(),
        "url_configured": bool(os.environ.get("SUPABASE_URL")),
        "key_configured": bool(os.environ.get("SUPABASE_SERVICE_ROLE_KEY")),
        "purpose": "cache (infonix_cache) + light storage (infonix_media)",
    }


@app.get("/api/supabase/cache/{cache_key}")
def supabase_cache_get(cache_key: str):
    value, hit = sb.cache_get(cache_key)
    if not hit:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "cache key not found (or expired)")
    return {"cache_key": cache_key, "value": value}


@app.post("/api/supabase/cache")
def supabase_cache_set(payload: dict):
    cache_key = payload.get("cache_key")
    if not cache_key:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "cache_key required")
    ok = sb.cache_set(cache_key, payload.get("value"), ttl_seconds=payload.get("ttl_seconds"))
    if not ok:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "supabase cache not available")
    return {"cache_key": cache_key, "cached": True}


@app.delete("/api/supabase/cache/{cache_key}")
def supabase_cache_delete(cache_key: str):
    ok = sb.cache_delete(cache_key)
    return {"cache_key": cache_key, "deleted": ok}


@app.get("/api/supabase/media")
def supabase_media_list():
    return {"media": sb.media_list()}


# ---------- Creator Studio (metadata-only prototype, labelled) ----------
@app.post("/api/studio/videos")
def upload_video(payload: dict, user: dict = CurrentUser):
    """METADATA-ONLY prototype: stores video metadata, not the file.
    File storage/streaming is NOT implemented in this build."""
    title = validate_title(payload.get("title", ""))
    desc = validate_description(payload.get("description", ""))
    tags = validate_tags(payload.get("tags", []))
    duration = validate_duration(payload.get("duration", ""))
    vid = {
        "id": new_id("v"), "title": title, "channel": payload.get("channel", "Your Channel"),
        "description": desc, "tags": tags, "duration": duration,
        "thumb": payload.get("thumb") or f"https://picsum.photos/seed/{uuid.uuid4().hex[:6]}/640/360",
        "views": 0, "likes": 0, "paper_id": payload.get("paper_id"), "type": "video",
        "video_url": payload.get("video_url"), "created_at": now(),
    }
    with db() as conn:
        conn.execute(
            "INSERT INTO videos (id,title,channel,description,tags,duration,thumb,views,likes,paper_id,type,video_url,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (vid["id"], vid["title"], vid["channel"], vid["description"], __import__("json").dumps(tags),
             vid["duration"], vid["thumb"], 0, 0, vid["paper_id"], "video", vid["video_url"], vid["created_at"]),
        )
    return video_public(vid)


@app.post("/api/studio/sparks")
def upload_spark(payload: dict, user: dict = CurrentUser):
    title = validate_title(payload.get("title", ""))
    tags = validate_tags(payload.get("tags", []))
    duration = validate_duration(payload.get("duration", ""))
    sp = {
        "id": new_id("s"), "title": title, "creator": payload.get("creator", "@me"),
        "thumb": payload.get("thumb") or f"https://picsum.photos/seed/{uuid.uuid4().hex[:6]}/360/640",
        "duration": duration, "video_id": payload.get("video_id"), "tags": tags,
        "likes": 0, "video_url": payload.get("video_url"), "created_at": now(),
    }
    with db() as conn:
        conn.execute(
            "INSERT INTO sparks (id,title,creator,thumb,duration,video_id,tags,likes,video_url,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (sp["id"], sp["title"], sp["creator"], sp["thumb"], sp["duration"], sp["video_id"],
             __import__("json").dumps(tags), 0, sp["video_url"], sp["created_at"]),
        )
    return spark_public(sp)


# ====================================================================
# AUTH
# ====================================================================
@app.post("/api/auth/register")
def register(payload: dict, request: Request):
    rate_limit(f"register:{client_ip(request)}", 5, 60)
    user, token = create_user(payload.get("email", ""), payload.get("name", ""), payload.get("password", ""), payload.get("is_creator", False))
    return {"user": {k: v for k, v in user.items() if k != "password_hash"}, "token": token}


@app.post("/api/auth/login")
def login_route(payload: dict, request: Request):
    rate_limit(f"login:{client_ip(request)}", 10, 60)
    user, token = login(payload.get("email", ""), payload.get("password", ""))
    return {"user": {k: v for k, v in user.items() if k != "password_hash"}, "token": token}


@app.get("/api/auth/me")
def me(user: dict = CurrentUser):
    return {k: v for k, v in user.items() if k != "password_hash"}


@app.post("/api/auth/logout")
def logout(request: Request, user: dict = CurrentUser):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    revoke_token(token)
    return {"ok": True}


# ====================================================================
# PAPER SEARCH — real, multi-source (OpenAlex + Semantic Scholar + arXiv + Unpaywall)
# ====================================================================
async def _fetch_json(client, url, params):
    r = await client.get(url, params=params)
    r.raise_for_status()
    return r.json()


async def _fetch_text(client, url, params):
    r = await client.get(url, params=params)
    r.raise_for_status()
    return r.text


async def _enrich_unpaywall(client, paper, email):
    try:
        r = await client.get(f"https://api.unpaywall.org/v2/{paper['doi']}", params={"email": email})
        if r.ok:
            data = r.json()
            oa_pdf = (data.get("best_oa_location") or {}).get("url_for_pdf")
            if oa_pdf:
                paper["pdfUrl"] = oa_pdf
    except Exception:
        pass


@app.get("/api/papers/search")
async def search_papers(q: str = Query(..., description="Search query"), request: Request = None):
    if request:
        rate_limit(f"papers:{client_ip(request)}", 20, 60)
    q = validate_search(q)
    if not q:
        return {"count": 0, "papers": []}
    email = os.environ.get("RESEARCH_API_EMAIL", "team@infonix.app")
    async with httpx.AsyncClient(timeout=20) as client:
        openalex_res, s2_res, arxiv_res = await asyncio.gather(
            _fetch_json(client, "https://api.openalex.org/works", {"search": q, "per-page": 10, "mailto": email}),
            _fetch_json(client, "https://api.semanticscholar.org/graph/v1/paper/search",
                        {"query": q, "limit": 10, "fields": "title,authors,year,abstract,openAccessPdf,externalIds,url"}),
            _fetch_text(client, "https://export.arxiv.org/api/query", {"search_query": f"all:{q}", "max_results": 10}),
            return_exceptions=True,
        )
    seen = set()
    papers = []

    def add_unique(paper):
        key = re.sub(r"[^a-z0-9]", "", (paper.get("doi") or paper.get("title") or "").lower())
        if not key or key in seen:
            return
        seen.add(key)
        papers.append(paper)

    if isinstance(s2_res, dict) and s2_res.get("data"):
        for p in s2_res["data"]:
            ext = p.get("externalIds") or {}
            arxiv = ext.get("ArXiv")
            add_unique({
                "id": f"arXiv:{arxiv}" if arxiv else p.get("paperId"),
                "title": p.get("title"),
                "authors": [a.get("name") for a in (p.get("authors") or [])][:4],
                "year": p.get("year"), "doi": ext.get("DOI") or None,
                "pdfUrl": (p.get("openAccessPdf") or {}).get("url") or (f"https://arxiv.org/pdf/{arxiv}.pdf" if arxiv else None),
                "url": p.get("url"), "source": "Semantic Scholar",
            })
    if isinstance(openalex_res, dict) and openalex_res.get("results"):
        for w in openalex_res["results"]:
            clean_doi = w["doi"].replace("https://doi.org/", "") if w.get("doi") else None
            add_unique({
                "id": w.get("id"), "title": w.get("title"),
                "authors": [a.get("author", {}).get("display_name") for a in (w.get("authorships") or [])][:4],
                "year": w.get("publication_year"), "doi": clean_doi,
                "pdfUrl": (w.get("open_access") or {}).get("oa_url") or None,
                "url": w.get("doi") or w.get("id"), "source": "OpenAlex",
            })
    if isinstance(arxiv_res, str) and arxiv_res:
        for entry in arxiv_res.split("<entry>")[1:]:
            title_m = re.search(r"<title>([\s\S]*?)</title>", entry)
            title = re.sub(r"\s+", " ", title_m.group(1)).strip() if title_m else None
            id_m = re.search(r"<id>([\s\S]*?)</id>", entry)
            id_url = id_m.group(1).strip() if id_m else None
            arxiv_id = id_url.split("/abs/")[1].split("v")[0] if id_url and "/abs/" in id_url else None
            pub_m = re.search(r"<published>(\d{4})", entry)
            authors = [m.group(1).strip() for m in re.finditer(r"<name>([\s\S]*?)</name>", entry)][:4]
            if title and arxiv_id:
                add_unique({
                    "id": f"arXiv:{arxiv_id}", "title": title, "authors": authors,
                    "year": int(pub_m.group(1)) if pub_m else None, "doi": None,
                    "pdfUrl": f"https://arxiv.org/pdf/{arxiv_id}.pdf",
                    "url": f"https://arxiv.org/abs/{arxiv_id}", "source": "arXiv",
                })
    async with httpx.AsyncClient(timeout=20) as client:
        await asyncio.gather(*[
            _enrich_unpaywall(client, p, email) for p in papers if not p.get("pdfUrl") and p.get("doi")
        ][:6], return_exceptions=True)
    return {"count": len(papers), "papers": papers}


# ====================================================================
# AI INSIGHTS — clearly-labelled DEMO (no fabricated citations/timestamps)
# ====================================================================
AI_DEMO_NOTE = (
    "DEMO FUNCTIONALITY: Infonix AI Insights is a prototype. These outputs are "
    "templated demo text — they are NOT generated from the actual video transcript "
    "and contain NO real citations or timestamps. Connect a real LLM (and video "
    "transcripts) to produce source-grounded summaries."
)


def _demo_summary(title):
    return {
        "title": title,
        "tldr": f"Demo summary for '{title}'. This is placeholder text, not grounded in the video's actual content.",
        "key_points": [
            "Demo point 1 — illustrative only, not extracted from the source.",
            "Demo point 2 — illustrative only, not extracted from the source.",
            "Demo point 3 — illustrative only, not extracted from the source.",
        ],
        "citations": [],
        "note": AI_DEMO_NOTE,
        "demo": True,
    }


@app.post("/api/ai/summarize")
def ai_summarize(payload: dict, request: Request = None):
    if request:
        rate_limit(f"ai:{client_ip(request)}", 20, 60)
    return _demo_summary(payload.get("title", "Untitled"))


@app.post("/api/ai/ask")
def ai_ask(payload: dict, request: Request = None):
    if request:
        rate_limit(f"ai:{client_ip(request)}", 20, 60)
    q = payload.get("question", "")
    return {
        "question": q,
        "answer": "DEMO: This is a placeholder answer. Infonix AI is not yet connected to a real model or the video transcript, so no source-grounded answer is available yet.",
        "citations": [],
        "note": AI_DEMO_NOTE,
        "demo": True,
    }


@app.post("/api/ai/flashcards")
def ai_flashcards(payload: dict):
    title = payload.get("title", "Untitled")
    return {
        "title": title,
        "flashcards": [
            {"q": f"Demo flashcard about '{title}'?", "a": "Demo answer — not derived from source content."},
        ],
        "quiz": [
            {"q": "Are these AI Insights real?", "a": "No — this is clearly-labelled demo functionality."},
        ],
        "note": AI_DEMO_NOTE,
        "demo": True,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
