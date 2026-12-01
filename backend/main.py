"""
Infonix Backend — Full Free Infotainment Platform
YouTube-like + arXiv/Sci-Hub papers + AI Insights + Sparks.
Everything is FREE: no paywall, free AI tier, open/legal paper sources.

In-memory mock storage (swap for Postgres in production).
"""
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import httpx
import os
import re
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
# CURATED SLOPH-FREE EDUCATIONAL CHANNELS DIRECTORY (74 channels)
# ====================================================================
DIRECTORY = [
    # --- 1. Physics, Space & Deep Science ---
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
    # --- 2. Pure & Visual Mathematics ---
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
    # --- 3. Computer Science, AI & Low-Level Systems ---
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
    # --- 4. Engineering, Hardware & Making ---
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
    # --- 5. Chemistry, Biology & Medicine ---
    {"name": "NileRed", "handle": "@NileRed", "category": "Chemistry, Biology & Medicine", "subscribers": 3000000, "bio": "Real lab organic chemistry and synthesis experiments."},
    {"name": "Periodic Videos", "handle": "@periodicvideos", "category": "Chemistry, Biology & Medicine", "subscribers": 4400000, "bio": "Every element on the periodic table tested in real labs."},
    {"name": "Chubbyemu", "handle": "@chubbyemu", "category": "Chemistry, Biology & Medicine", "subscribers": 8400000, "bio": "Medical case studies, toxicology, and human biochemistry."},
    {"name": "Kurzgesagt", "handle": "@kurzgesagt", "category": "Chemistry, Biology & Medicine", "subscribers": 23000000, "bio": "Animated deep-dives into immunology, space, and systems."},
    {"name": "Journey to the Microcosmos", "handle": "@microcosmos", "category": "Chemistry, Biology & Medicine", "subscribers": 1400000, "bio": "Microscopic organisms and cellular biology."},
    {"name": "Institute of Human Anatomy", "handle": "@TheAnatomyLab", "category": "Chemistry, Biology & Medicine", "subscribers": 2400000, "bio": "Real human anatomy and physiology breakdowns."},
    {"name": "Amoeba Sisters", "handle": "@AmoebaSisters", "category": "Chemistry, Biology & Medicine", "subscribers": 5200000, "bio": "High-clarity cell biology, genetics, and biochemistry."},
    {"name": "Tyler DeWitt", "handle": "@tdewitt451", "category": "Chemistry, Biology & Medicine", "subscribers": 780000, "bio": "Crystal-clear foundational chemistry."},
    # --- 6. Systems, Economics, History & Geopolitics ---
    {"name": "CGP Grey", "handle": "@CGPGrey", "category": "Systems, Economics, History & Geopolitics", "subscribers": 5700000, "bio": "Systems, voting math, history, and sharp visual explainers."},
    {"name": "Wendover Productions", "handle": "@Wendoverproductions", "category": "Systems, Economics, History & Geopolitics", "subscribers": 6600000, "bio": "Logistics, aviation, economics, and global supply chains."},
    {"name": "RealLifeLore", "handle": "@RealLifeLore", "category": "Systems, Economics, History & Geopolitics", "subscribers": 7700000, "bio": "Geopolitics, geography, and modern history."},
    {"name": "Polymatter", "handle": "@PolyMatter", "category": "Systems, Economics, History & Geopolitics", "subscribers": 750000, "bio": "Asian economics, tech policy, and deep geopolitical analysis."},
    {"name": "Economics Explained", "handle": "@EconomicsExplained", "category": "Systems, Economics, History & Geopolitics", "subscribers": 4300000, "bio": "Macroeconomics, global markets, and country breakdowns."},
    {"name": "LEMMiNO", "handle": "@LEMMiNO", "category": "Systems, Economics, History & Geopolitics", "subscribers": 1900000, "bio": "Documentary-grade deep dives into mysteries, space, and history."},
    {"name": "OverSimplified", "handle": "@OverSimplified", "category": "Systems, Economics, History & Geopolitics", "subscribers": 8500000, "bio": "World history events with fast-paced clarity."},
    {"name": "Kraut", "handle": "@Kraut_the_Parrot", "category": "Systems, Economics, History & Geopolitics", "subscribers": 1100000, "bio": "Long-form history, political science, and international relations."},
    # --- 7. Indian Slop-Free Science, Math & Tech ---
    {"name": "Physics Wallah", "handle": "@PhysicsWallah", "category": "Indian STEM Education", "subscribers": 12000000, "bio": "Core JEE/NEET physics & chemistry fundamentals."},
    {"name": "Mohit Tyagi", "handle": "@MohitTyagi", "category": "Indian STEM Education", "subscribers": 5800000, "bio": "Pure, rigorous JEE Advanced mathematics lectures."},
    {"name": "NPTEL", "handle": "@iit", "category": "Indian STEM Education", "subscribers": 6400000, "bio": "Full university-grade engineering, CS, and science courses (IITs & IISc)."},
    {"name": "Gareeb Scientist", "handle": "@GareebScientist", "category": "Indian STEM Education", "subscribers": 7100000, "bio": "Indian space tech, ISRO missions, and science journalism."},
    {"name": "But Why", "handle": "@ButWhy", "category": "Indian STEM Education", "subscribers": 3800000, "bio": "Indian science, history, and curiosity-driven explainers."},
    {"name": "Think School", "handle": "@ThinkSchool", "category": "Indian STEM Education", "subscribers": 5100000, "bio": "Indian business, geopolitics, and economic case studies."},
    {"name": "CodeWithHarry", "handle": "@CodeWithHarry", "category": "Indian STEM Education", "subscribers": 6300000, "bio": "Practical programming, Python, and web dev in Hindi/English."},
    {"name": "Take U Forward", "handle": "@takeUforward", "category": "Indian STEM Education", "subscribers": 4700000, "bio": "Data structures, algorithms, and competitive programming."},
]

# Register curated channels into the channel store (unique id per channel)
for i, ch in enumerate(DIRECTORY):
    cid = f"c_dir_{i}"
    DB["channels"][ch["name"]] = {
        "id": cid,
        "name": ch["name"],
        "owner": "curated",
        "subscribers": ch["subscribers"],
        "avatar": f"https://picsum.photos/seed/{ch['name'].lower().replace(' ', '')}/100/100",
        "bio": ch["bio"],
        "handle": ch["handle"],
        "category": ch["category"],
        "curated": True,
    }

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

def _build_directory():
    """Curated slop-free educational channels, grouped by category."""
    curated = [c for c in DB["channels"].values() if c.get("curated")]
    by_cat = {}
    for c in curated:
        by_cat.setdefault(c["category"], []).append(channel_public(c))
    # Order categories as given in the directory
    order = ["Physics, Space & Deep Science", "Pure & Visual Mathematics",
             "Computer Science, AI & Low-Level Systems", "Engineering, Hardware & Making",
             "Chemistry, Biology & Medicine", "Systems, Economics, History & Geopolitics",
             "Indian STEM Education"]
    groups = []
    for cat in order:
        if cat in by_cat:
            groups.append({"category": cat, "channels": by_cat[cat]})
    return {"total": len(curated), "categories": groups}

@app.get("/api/directory/{name}")
def get_directory_channel(name: str):
    ch = DB["channels"].get(name)
    if not ch:
        raise HTTPException(404, "channel not found")
    vids = [v for v in DB["videos"].values() if v["channel"] == name]
    return {**channel_public(ch), "videos": [video_public(v) for v in vids]}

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
# PAPER SEARCH — free, legal, multi-source (OpenAlex + S2 + arXiv + Unpaywall)
# Ported from the user's route — same logic, Python/FastAPI.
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
    """Fill a missing PDF via Unpaywall (only for papers with a DOI)."""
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
async def search_papers(q: str = Query(..., description="Search query")):
    """Aggregate free paper sources: OpenAlex + Semantic Scholar + arXiv,
    enriched with Unpaywall open-access PDFs."""
    q = (q or "").strip()
    if not q:
        return {"count": 0, "papers": []}

    email = os.environ.get("RESEARCH_API_EMAIL", "team@infonix.app")

    # 1. Call OpenAlex, Semantic Scholar, and arXiv in parallel
    async with httpx.AsyncClient(timeout=20) as client:
        openalex_res, s2_res, arxiv_res = await asyncio.gather(
            _fetch_json(client, "https://api.openalex.org/works",
                        {"search": q, "per-page": 10, "mailto": email}),
            _fetch_json(client, "https://api.semanticscholar.org/graph/v1/paper/search",
                        {"query": q, "limit": 10,
                         "fields": "title,authors,year,abstract,openAccessPdf,externalIds,url"}),
            _fetch_text(client, "https://export.arxiv.org/api/query",
                        {"search_query": f"all:{q}", "max_results": 10}),
            return_exceptions=True,
        )

    # Dedupe by DOI or title
    seen = set()
    papers = []

    def add_unique(paper):
        key = re.sub(r"[^a-z0-9]", "", (paper.get("doi") or paper.get("title") or "").lower())
        if not key or key in seen:
            return
        seen.add(key)
        papers.append(paper)

    # 2. Parse Semantic Scholar
    if isinstance(s2_res, dict) and s2_res.get("data"):
        for p in s2_res["data"]:
            ext = p.get("externalIds") or {}
            arxiv = ext.get("ArXiv")
            add_unique({
                "id": f"arXiv:{arxiv}" if arxiv else p.get("paperId"),
                "title": p.get("title"),
                "authors": [a.get("name") for a in (p.get("authors") or [])][:4],
                "year": p.get("year"),
                "doi": ext.get("DOI") or None,
                "pdfUrl": (p.get("openAccessPdf") or {}).get("url")
                          or (f"https://arxiv.org/pdf/{arxiv}.pdf" if arxiv else None),
                "url": p.get("url"),
                "source": "Semantic Scholar",
            })

    # 3. Parse OpenAlex
    if isinstance(openalex_res, dict) and openalex_res.get("results"):
        for w in openalex_res["results"]:
            clean_doi = w["doi"].replace("https://doi.org/", "") if w.get("doi") else None
            add_unique({
                "id": w.get("id"),
                "title": w.get("title"),
                "authors": [a.get("author", {}).get("display_name") for a in (w.get("authorships") or [])][:4],
                "year": w.get("publication_year"),
                "doi": clean_doi,
                "pdfUrl": (w.get("open_access") or {}).get("oa_url") or None,
                "url": w.get("doi") or w.get("id"),
                "source": "OpenAlex",
            })

    # 4. Parse arXiv Atom XML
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
                    "id": f"arXiv:{arxiv_id}",
                    "title": title,
                    "authors": authors,
                    "year": int(pub_m.group(1)) if pub_m else None,
                    "doi": None,
                    "pdfUrl": f"https://arxiv.org/pdf/{arxiv_id}.pdf",
                    "url": f"https://arxiv.org/abs/{arxiv_id}",
                    "source": "arXiv",
                })

    # 5. Enrich missing PDFs via Unpaywall (for papers with DOI)
    async with httpx.AsyncClient(timeout=20) as client:
        await asyncio.gather(*[
            _enrich_unpaywall(client, p, email)
            for p in papers
            if not p.get("pdfUrl") and p.get("doi")
        ][:6], return_exceptions=True)

    return {"count": len(papers), "papers": papers}

# ====================================================================
# YOUTUBE API — real channel stats for the curated directory (free quota)
# Resolves @handle -> channel via channels.list?forHandle (1 unit each).
# ====================================================================
_YT_CACHE = {"data": None, "ts": 0.0}

async def _youtube_channel_by_handle(client, handle, key):
    handle_clean = (handle or "").lstrip("@")
    if not handle_clean:
        return None
    url = "https://www.googleapis.com/youtube/v3/channels"
    params = {"part": "snippet,statistics", "forHandle": handle_clean, "key": key}
    try:
        r = await client.get(url, params=params, timeout=20)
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
            "title": snip.get("title"),
            "subscribers": int(stats.get("subscriberCount", 0) or 0),
            "videos": int(stats.get("videoCount", 0) or 0),
            "views": int(stats.get("viewCount", 0) or 0),
            "avatar": (snip.get("thumbnails", {}).get("high", {}).get("url")),
            "description": (snip.get("description") or "")[:300],
        }
    except Exception:
        return None

async def _enrich_directory(key):
    """Fetch real stats for all curated channels, 5 concurrent at a time."""
    async with httpx.AsyncClient() as client:
        sem = asyncio.Semaphore(5)
        async def fetch(ch):
            async with sem:
                return ch["name"], await _youtube_channel_by_handle(client, ch["handle"], key)
        results = await asyncio.gather(*[fetch(ch) for ch in DIRECTORY])
    return {name: data for name, data in results if data}

@app.get("/api/youtube/refresh")
async def youtube_refresh():
    """Force-refresh the cached YouTube stats for the directory."""
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        return {"enriched": 0, "error": "YOUTUBE_API_KEY not set"}
    _YT_CACHE["data"] = await _enrich_directory(key)
    _YT_CACHE["ts"] = time.time()
    return {"enriched": len(_YT_CACHE["data"])}

# Merge real YouTube stats into the directory response (cached 1h)
_orig_list_directory = _build_directory

@app.get("/api/directory")
async def list_directory_enriched(refresh: bool = False):
    base = _orig_list_directory()
    key = os.environ.get("YOUTUBE_API_KEY")
    if key:
        if refresh or not _YT_CACHE["data"] or (time.time() - _YT_CACHE["ts"]) > 3600:
            _YT_CACHE["data"] = await _enrich_directory(key)
            _YT_CACHE["ts"] = time.time()
        yt = _YT_CACHE["data"] or {}
        for group in base["categories"]:
            for ch in group["channels"]:
                real = yt.get(ch["name"])
                if real:
                    ch["subscribers"] = real.get("subscribers", ch.get("subscribers", 0))
                    ch["subscribers_str"] = fmt(real.get("subscribers", 0))
                    if real.get("avatar"):
                        ch["avatar"] = real["avatar"]
                    ch["videos"] = real.get("videos")
                    ch["channelId"] = real.get("channelId")
        base["youtube_enriched"] = True
    else:
        base["youtube_enriched"] = False
    return base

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
