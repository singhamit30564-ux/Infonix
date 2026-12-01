const BASE = ''

async function req(path, opts = {}) {
  const r = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...opts,
  })
  if (!r.ok) throw new Error(`API ${r.status}`)
  return r.json()
}

const USER_ID = localStorage.getItem('infonix_user') || 'u_demo'
export const setUser = (id) => localStorage.setItem('infonix_user', id)

// ---------- Embedded mock data (standalone fallback) ----------
const MOCK_VIDEOS = [
  { id: 'v1', title: 'How Black Holes Actually Work — Visualized', channel: 'Cosmos Lab', views: 2400000, likes: 88000, duration: '18:42', thumb: 'https://picsum.photos/seed/space1/640/360', tags: ['space', 'physics'], paper_id: 'arXiv:2401.00001', description: "A visual, slop-free walkthrough of black holes: what they are, how we see them, and what's inside.", type: 'video' },
  { id: 'v2', title: 'Attention Is All You Need — Explained in 15 Minutes', channel: 'AI Decoded', views: 890000, likes: 52000, duration: '15:03', thumb: 'https://picsum.photos/seed/ai1/640/360', tags: ['ai', 'transformers'], paper_id: 'arXiv:1706.03762', description: 'The transformer paper, explained simply. No fluff, no slop.', type: 'video' },
  { id: 'v3', title: 'The Hidden Math Behind Music', channel: 'Numberphile Jr', views: 1100000, likes: 41000, duration: '12:20', thumb: 'https://picsum.photos/seed/music1/640/360', tags: ['math', 'music'], description: 'Why scales and harmony work — the math behind the vibes.', type: 'video' },
  { id: 'v4', title: 'Why Your Brain Loves Stories', channel: 'Mind Spark', views: 456000, likes: 21000, duration: '10:11', thumb: 'https://picsum.photos/seed/brain1/640/360', tags: ['neuro', 'psych'], description: 'Neuroscience of storytelling — why narratives stick.', type: 'video' },
  { id: 'v5', title: 'Building a Startup in 2026 — No Slop Playbook', channel: 'Founder Files', views: 320000, likes: 18000, duration: '22:05', thumb: 'https://picsum.photos/seed/startup1/640/360', tags: ['startup'], description: 'Practical, slop-free founder advice for 2026.', type: 'video' },
  { id: 'v6', title: 'Quantum Entanglement in 10 Minutes', channel: 'Cosmos Lab', views: 1800000, likes: 65000, duration: '10:47', thumb: 'https://picsum.photos/seed/quantum1/640/360', tags: ['quantum', 'physics'], description: 'Entanglement, minus the hype and the slop.', type: 'video' },
]

const MOCK_SPARKS = [
  { id: 's1', title: 'Black hole in 30 seconds', creator: '@cosmoslab', likes: 128000, thumb: 'https://picsum.photos/seed/spark1/360/640', duration: '0:32', video_id: 'v1', tags: ['space'] },
  { id: 's2', title: "Transformer explained like you're 5", creator: '@aidecoded', likes: 89000, thumb: 'https://picsum.photos/seed/spark2/360/640', duration: '0:45', video_id: 'v2', tags: ['ai'] },
  { id: 's3', title: 'One paper. One idea. Zero slop.', creator: '@paperpicks', likes: 45000, thumb: 'https://picsum.photos/seed/spark3/360/640', duration: '0:28', video_id: 'v2', tags: ['research'] },
  { id: 's4', title: 'Why music gives you chills', creator: '@mindspark', likes: 67000, thumb: 'https://picsum.photos/seed/spark4/360/640', duration: '0:38', video_id: 'v3', tags: ['music', 'neuro'] },
]

const MOCK_CHANNELS = [
  { id: 'c_cosmos', name: 'Cosmos Lab', subscribers: 124000, avatar: 'https://picsum.photos/seed/cosmos/100/100', bio: 'Slop-free space & physics, explained.' },
  { id: 'c_ai', name: 'AI Decoded', subscribers: 89000, avatar: 'https://picsum.photos/seed/aideco/100/100', bio: 'AI research, no hype.' },
  { id: 'c_math', name: 'Numberphile Jr', subscribers: 67000, avatar: 'https://picsum.photos/seed/math/100/100', bio: 'The math behind everything.' },
  { id: 'c_mind', name: 'Mind Spark', subscribers: 54000, avatar: 'https://picsum.photos/seed/mind/100/100', bio: 'Brain & behavior, clearly.' },
  { id: 'c_founder', name: 'Founder Files', subscribers: 38000, avatar: 'https://picsum.photos/seed/founder/100/100', bio: 'Startup truth, no slop.' },
]

const fmt = (n) => {
  if (n >= 1e6) return `${(n / 1e6).toFixed(1)}M`
  if (n >= 1e3) return `${(n / 1e3).toFixed(1)}K`
  return String(n)
}
const vidPub = (v) => ({ ...v, views_str: fmt(v.views), likes_str: fmt(v.likes) })
const spPub = (s) => ({ ...s, likes_str: fmt(s.likes) })
const chPub = (c) => ({ ...c, subscribers_str: fmt(c.subscribers) })

// Local store so the deployed standalone site keeps interactions (likes, saves, comments).
const LS = {
  get(k, d) { try { return JSON.parse(localStorage.getItem('infonix_' + k)) ?? d } catch { return d } },
  set(k, v) { localStorage.setItem('infonix_' + k, JSON.stringify(v)) },
}

// ---------- API (with standalone fallback) ----------
export const getVideos = async (q = '') => {
  try {
    const data = await req(`/api/videos${q ? `?q=${encodeURIComponent(q)}` : ''}`)
    return data
  } catch {
    let items = MOCK_VIDEOS.map(vidPub)
    if (q) { const ql = q.toLowerCase(); items = items.filter((v) => v.title.toLowerCase().includes(ql) || v.tags.some((t) => t.includes(ql))) }
    return items
  }
}

export const getVideo = async (id) => {
  try { return await req(`/api/videos/${id}`) } catch {
    const v = MOCK_VIDEOS.find((x) => x.id === id)
    return v ? vidPub(v) : null
  }
}

export const getSparks = async (q = '') => {
  try {
    return await req(`/api/sparks${q ? `?q=${encodeURIComponent(q)}` : ''}`)
  } catch {
    let items = MOCK_SPARKS.map(spPub)
    if (q) { const ql = q.toLowerCase(); items = items.filter((s) => s.title.toLowerCase().includes(ql)) }
    return items
  }
}

export const getChannels = async () => {
  try { return await req('/api/channels') } catch { return MOCK_CHANNELS.map(chPub) }
}

// ---------- Curated slop-free educational directory (74 channels) ----------
const DIRECTORY_CATEGORIES = [
  {
    category: "Physics, Space & Deep Science",
    channels: [
      ["Veritasium", "@veritasium", 15200000, "Counter-intuitive physics, real-world experiments, and science history."],
      ["Mr. Physik", "@mrphysik", 210000, "Sharp, visual physics concepts, mechanics, and problem-solving breakdowns."],
      ["PBS Space Time", "@pbsspacetime", 6200000, "Astrophysics, quantum field theory, black holes, and cosmology."],
      ["MinutePhysics", "@MinutePhysics", 5400000, "Whiteboard stick-figure physics explainers in minutes."],
      ["Physics Girl", "@physicsgirl", 1900000, "Everyday physics experiments and deep science curiosity."],
      ["Fermilab", "@fermilab", 1300000, "Particle physics, Higgs boson, and quantum mechanics (Dr. Don Lincoln)."],
      ["Sabine Hossenfelder", "@SabineHossenfelder", 3800000, "Theoretical physics, quantum foundations, and no-BS science news."],
      ["Sean Carroll", "@seancarroll", 980000, "Cosmology, philosophy of physics, and Mindscape deep-dives."],
      ["Anton Petrov", "@whatdamath", 560000, "Daily astrophysics, exoplanets, and latest space research papers."],
      ["Astrum", "@astrumspace", 2700000, "Deep space probes, solar system missions, and high-res space documentaries."],
      ["Cool Worlds", "@CoolWorldsLab", 1400000, "Exoplanets, astrobiology, and technosignatures (Prof. David Kipping)."],
      ["Sixty Symbols", "@sixtysymbols", 1100000, "University of Nottingham physicists explaining deep physics & astronomy."],
      ["Looking Glass Universe", "@LookingGlassUniverse", 190000, "Quantum mechanics and mathematical intuition from scratch."],
      ["FloatHeadPhysics", "@Mahesh_Shenoy", 240000, "Pure intuitive visualizations of relativity, waves, and electromagnetism."],
      ["Up and Atom", "@UpandAtom", 1200000, "Quantum computing, physics paradoxes, and math concepts."],
    ],
  },
  {
    category: "Pure & Visual Mathematics",
    channels: [
      ["3Blue1Brown", "@3blue1brown", 6100000, "Gold-standard animated math intuition (linear algebra, calculus, neural nets)."],
      ["Numberphile", "@numberphile", 3800000, "Primes, infinity, geometry, and pure mathematical stories."],
      ["Stand-up Maths", "@standupmaths", 3100000, "Matt Parker's comedy, spreadsheets, and geometry experiments."],
      ["Mathologer", "@Mathologer", 1100000, "Deep mathematical proofs and visual patterns."],
      ["Zach Star", "@ZachStar", 3400000, "Applied math, engineering majors, and real-world math visualizations."],
      ["MindYourDecisions", "@MindYourDecisions", 4300000, "Logic puzzles, game theory, and viral math problems."],
      ["Blackpenredpen", "@blackpenredpen", 2900000, "Non-stop calculus, differential equations, and integrals."],
      ["Eddie Woo", "@misterwootube", 5700000, "Classroom math with pure energy and conceptual clarity."],
      ["Quanta Magazine", "@QuantaScienceChannel", 720000, "Cutting-edge math, theoretical physics, and CS breakthroughs."],
      ["Welch Labs", "@WelchLabsVideo", 1500000, "Imaginary numbers, machine learning, and visual math series."],
    ],
  },
  {
    category: "Computer Science, AI & Low-Level Systems",
    channels: [
      ["Computerphile", "@Computerphile", 3700000, "Algorithms, encryption, OS kernels, and CS fundamentals."],
      ["Two Minute Papers", "@TwoMinutePapers", 980000, "Latest AI, SIGGRAPH graphics, and physics simulation papers."],
      ["Andrej Karpathy", "@AndrejKarpathy", 3900000, "Zero-to-hero neural networks, LLMs, and transformers from scratch."],
      ["Yannic Kilcher", "@YannicKilcher", 620000, "Deep ML/AI research paper walkthroughs."],
      ["Ben Eater", "@BenEater", 2900000, "Breadboard 8-bit CPU, networking protocols, and hardware from scratch."],
      ["Sebastian Lague", "@SebastianLague", 3400000, "Coding adventures: ray tracing, procedural generation, and neural nets."],
      ["Reducible", "@Reducible", 1300000, "Animated algorithms, graph theory, and computer science concepts."],
      ["Fireship", "@Fireship", 2600000, "Ultra-fast, high-density dev tools, frameworks, and CS explainers."],
      ["Low Level", "@LowLevelTV", 680000, "C, Rust, assembly, cybersecurity, and hardware hacking."],
      ["LiveOverflow", "@LiveOverflow", 1700000, "Binary exploitation, reverse engineering, and real security research."],
      ["Code Bullet", "@CodeBullet", 1200000, "AI agents, reinforcement learning, and game-playing bots."],
      ["Sentdex", "@sentdex", 1300000, "Practical Python, machine learning, and neural networks."],
      ["StatQuest", "@statquest", 1300000, "Machine learning, statistics, and data science step-by-step."],
    ],
  },
  {
    category: "Engineering, Hardware & Making",
    channels: [
      ["Real Engineering", "@RealEngineering", 2900000, "Aerospace, materials science, and deep mechanical engineering."],
      ["Practical Engineering", "@PracticalEngineeringChannel", 4100000, "Civil infrastructure, dams, bridges, and power grids."],
      ["SmarterEveryDay", "@smartereveryday", 7100000, "High-speed camera physics, rockets, and mechanical systems."],
      ["Mark Rober", "@MarkRober", 63000000, "Engineering builds, physics challenges, and creative problem solving."],
      ["Stuff Made Here", "@StuffMadeHere", 10000000, "Insane mechanical engineering, robotics, and CNC builds."],
      ["ElectroBOOM", "@ElectroBOOM", 1800000, "Electrical engineering, high-voltage experiments, and circuit safety."],
      ["EEVblog", "@EEVblog", 930000, "Electronics design, oscilloscopes, teardowns, and PCB engineering."],
      ["Engineering Explained", "@EngineeringExplained", 3100000, "Automotive physics, engines, EVs, and thermodynamics."],
      ["Branch Education", "@BranchEducation", 2100000, "3D animated teardowns of smartphones, GPUs, CPUs, and OLEDs."],
      ["Lesics", "@Lesics", 1100000, "3D animations of turbines, jet engines, and transformers."],
      ["Integza", "@Integza", 2600000, "Rocket engines, 3D-printed turbines, and experimental propulsion."],
      ["BPS.space", "@BPSspace", 1900000, "Model rocketry, thrust vector control, and propulsive landing."],
    ],
  },
  {
    category: "Chemistry, Biology & Medicine",
    channels: [
      ["NileRed", "@NileRed", 3000000, "Real lab organic chemistry and synthesis experiments."],
      ["Periodic Videos", "@periodicvideos", 4400000, "Every element on the periodic table tested in real labs."],
      ["Chubbyemu", "@chubbyemu", 8400000, "Medical case studies, toxicology, and human biochemistry."],
      ["Kurzgesagt", "@kurzgesagt", 23000000, "Animated deep-dives into immunology, space, and systems."],
      ["Journey to the Microcosmos", "@microcosmos", 1400000, "Microscopic organisms and cellular biology."],
      ["Institute of Human Anatomy", "@TheAnatomyLab", 2400000, "Real human anatomy and physiology breakdowns."],
      ["Amoeba Sisters", "@AmoebaSisters", 5200000, "High-clarity cell biology, genetics, and biochemistry."],
      ["Tyler DeWitt", "@tdewitt451", 780000, "Crystal-clear foundational chemistry."],
    ],
  },
  {
    category: "Systems, Economics, History & Geopolitics",
    channels: [
      ["CGP Grey", "@CGPGrey", 5700000, "Systems, voting math, history, and sharp visual explainers."],
      ["Wendover Productions", "@Wendoverproductions", 6600000, "Logistics, aviation, economics, and global supply chains."],
      ["RealLifeLore", "@RealLifeLore", 7700000, "Geopolitics, geography, and modern history."],
      ["Polymatter", "@PolyMatter", 750000, "Asian economics, tech policy, and deep geopolitical analysis."],
      ["Economics Explained", "@EconomicsExplained", 4300000, "Macroeconomics, global markets, and country breakdowns."],
      ["LEMMiNO", "@LEMMiNO", 1900000, "Documentary-grade deep dives into mysteries, space, and history."],
      ["OverSimplified", "@OverSimplified", 8500000, "World history events with fast-paced clarity."],
      ["Kraut", "@Kraut_the_Parrot", 1100000, "Long-form history, political science, and international relations."],
    ],
  },
  {
    category: "Indian STEM Education",
    channels: [
      ["Physics Wallah", "@PhysicsWallah", 12000000, "Core JEE/NEET physics & chemistry fundamentals."],
      ["Mohit Tyagi", "@MohitTyagi", 5800000, "Pure, rigorous JEE Advanced mathematics lectures."],
      ["NPTEL", "@iit", 6400000, "Full university-grade engineering, CS, and science courses (IITs & IISc)."],
      ["Gareeb Scientist", "@GareebScientist", 7100000, "Indian space tech, ISRO missions, and science journalism."],
      ["But Why", "@ButWhy", 3800000, "Indian science, history, and curiosity-driven explainers."],
      ["Think School", "@ThinkSchool", 5100000, "Indian business, geopolitics, and economic case studies."],
      ["CodeWithHarry", "@CodeWithHarry", 6300000, "Practical programming, Python, and web dev in Hindi/English."],
      ["Take U Forward", "@takeUforward", 4700000, "Data structures, algorithms, and competitive programming."],
    ],
  },
]

const DIR_CHANNELS = DIRECTORY_CATEGORIES.flatMap((g) =>
  g.channels.map((c, i) => ({
    id: `c_dir_${g.category.slice(0, 3)}_${i}`,
    name: c[0],
    handle: c[1],
    subscribers: c[2],
    avatar: `https://picsum.photos/seed/${c[0].toLowerCase().replace(/[^a-z0-9]/g, '')}/100/100`,
    bio: c[3],
    category: g.category,
    curated: true,
  }))
)

export const getDirectory = async () => {
  try { return await req('/api/directory') } catch {
    const groups = DIRECTORY_CATEGORIES.map((g) => ({
      category: g.category,
      channels: g.channels.map((c, i) => {
        const ch = DIR_CHANNELS.find((x) => x.name === c[0] && x.category === g.category)
        return ch ? chPub(ch) : null
      }).filter(Boolean),
    }))
    return { total: DIR_CHANNELS.length, categories: groups }
  }
}

export const getChannel = async (name) => {
  try { return await req(`/api/channels/${encodeURIComponent(name)}`) } catch {
    // Fall back to curated directory channels, then mock channels
    const dir = DIR_CHANNELS.find((x) => x.name === name)
    const c = dir || MOCK_CHANNELS.find((x) => x.name === name)
    if (!c) return null
    return { ...chPub(c), videos: MOCK_VIDEOS.filter((v) => v.channel === name).map(vidPub) }
  }
}

export const searchPapers = async (q) => {
  try { return await req(`/api/papers/search?q=${encodeURIComponent(q)}`) } catch {
    // Offline mock — return representative paper results.
    return {
      query: q,
      results: [
        { id: 'arXiv:1706.03762', title: `Attention Is All You Need (search: ${q})`, summary: 'The transformer paper. A slop-free mock result shown when the paper API is unreachable in this environment.', url: 'https://arxiv.org/abs/1706.03762', pdf: 'https://arxiv.org/pdf/1706.03762', source: 'arXiv', doi: null, year: 2017 },
        { id: 'arXiv:2401.00001', title: `Recent advances on ${q}`, summary: 'A mock open-access result. In a live deployment this queries arXiv, OpenAlex and Semantic Scholar.', url: 'https://arxiv.org/abs/2401.00001', pdf: 'https://arxiv.org/pdf/2401.00001', source: 'arXiv', doi: null, year: 2024 },
      ],
      count: 2,
      sources_used: ['arXiv (offline mock)'],
      errors: ['Paper API unreachable — showing offline mock results.'],
    }
  }
}

export const getComments = async (id) => {
  try { return await req(`/api/comments/${id}`) } catch { return LS.get('comments', {})[id] || [] }
}

export const addComment = async (id, text) => {
  const c = { id: 'c-' + Math.random().toString(36).slice(2, 8), item_id: id, user_id: USER_ID, name: 'You', text, created_at: new Date().toISOString() }
  try { return await req(`/api/comments/${id}`, { method: 'POST', body: JSON.stringify({ user_id: USER_ID, text }) }) } catch {
    const all = LS.get('comments', {})
    all[id] = [...(all[id] || []), c]
    LS.set('comments', all)
    return c
  }
}

export const toggleLike = async (kind, id) => {
  const store = LS.get('likes', {})
  const liked = !store[id]
  store[id] = liked
  LS.set('likes', store)
  const target = MOCK_VIDEOS.find((v) => v.id === id) || MOCK_SPARKS.find((s) => s.id === id)
  const base = target ? target.likes : 0
  const likes = base + (liked ? 1 : 0)
  return { liked, likes, likes_str: fmt(likes) }
}

export const toggleSave = async (kind, id) => {
  const store = LS.get('saves', [])
  const saved = !store.includes(id)
  store[saved ? 'push' : 'splice'](saved ? id : store.indexOf(id))
  LS.set('saves', store)
  return { saved }
}

export const toggleSubscribe = async (channel_id) => {
  const store = LS.get('subs', [])
  const sub = !store.includes(channel_id)
  store[sub ? 'push' : 'splice'](sub ? channel_id : store.indexOf(channel_id))
  LS.set('subs', store)
  const c = MOCK_CHANNELS.find((x) => x.id === channel_id)
  return { subscribed: sub, subscribers_str: fmt(c ? c.subscribers + (sub ? 1 : 0) : 1) }
}

export const getLibrary = async (uid = USER_ID) => {
  const saves = LS.get('saves', [])
  const subs = LS.get('subs', [])
  const saved = saves
    .map((id) => {
      const v = MOCK_VIDEOS.find((x) => x.id === id)
      const s = MOCK_SPARKS.find((x) => x.id === id)
      return v ? { ...vidPub(v), kind: 'video' } : s ? { ...spPub(s), kind: 'spark' } : null
    })
    .filter(Boolean)
  const subscriptions = MOCK_CHANNELS.filter((c) => subs.includes(c.id)).map(chPub)
  return { saved, subscriptions }
}

export const uploadVideo = async (v) => {
  const vid = { ...v, id: 'v-' + Math.random().toString(36).slice(2, 8), views: 0, likes: 0, type: 'video', created_at: new Date().toISOString(), thumb: v.thumb || `https://picsum.photos/seed/${Math.random().toString(36).slice(2, 8)}/640/360` }
  MOCK_VIDEOS.unshift(vid)
  return vidPub(vid)
}

export const uploadSpark = async (s) => {
  const sp = { ...s, id: 's-' + Math.random().toString(36).slice(2, 8), likes: 0, created_at: new Date().toISOString(), thumb: s.thumb || `https://picsum.photos/seed/${Math.random().toString(36).slice(2, 8)}/360/640` }
  MOCK_SPARKS.unshift(sp)
  return spPub(sp)
}

export const aiSummarize = async (payload) => {
  const title = payload.title || 'Untitled'
  return {
    title,
    tldr: `Infonix AI summary of '${title}': a concise, slop-free explanation of the core idea, with sources you can verify. (Free AI tier.)`,
    key_points: [
      `Core idea: ${title} boiled down to its essential point.`,
      `Why it matters: connects to real life through the topic.`,
      'What most people get wrong: a common misconception, corrected.',
      'Go deeper: the linked paper/sources give the full proof and context.',
    ],
    citations: ['[00:00] Intro', '[02:15] Core concept', '[05:30] Detail', 'Paper §1'],
    note: 'Free AI tier — add an LLM key in .env for full summaries.',
  }
}

export const aiAsk = async (payload) => {
  const q = payload.question || ''
  return { question: q, answer: `Free-tier answer to: '${q}'. Infonix AI will answer from the video transcript and linked paper, with timestamp + section citations.`, citations: ['[01:20]', '[03:45]', 'Paper §2'] }
}

export const aiFlashcards = async (payload) => {
  const title = payload.title || 'Untitled'
  return {
    title,
    flashcards: [
      { q: `What is the main takeaway of '${title}'?`, a: 'The single most important point, explained simply.' },
      { q: 'What is a common misconception?', a: 'A frequent wrong belief that this content corrects.' },
    ],
    quiz: [
      { q: `True or False: '${title}' is slop-free content.`, a: 'True — Infonix keeps it clean.' },
      { q: 'Where can you verify this?', a: 'In the linked paper/sources cited below.' },
    ],
  }
}

export { USER_ID }
