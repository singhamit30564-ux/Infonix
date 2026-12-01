// Infonix frontend API layer.
// Engineering status: talks to the real Infonix backend. No silent mock-data
// fallback — when the backend is unreachable, functions surface a clear error
// so pages can show an honest "backend not connected" state instead of fake data.

const BASE = import.meta.env.VITE_API_URL || ''

const TOKEN_KEY = 'infonix_token'
const USER_KEY = 'infonix_user'

export const getToken = () => localStorage.getItem(TOKEN_KEY)
export const setAuth = (token, user) => {
  if (token) localStorage.setItem(TOKEN_KEY, token)
  if (user) localStorage.setItem(USER_KEY, JSON.stringify(user))
}
export const clearAuth = () => {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(USER_KEY)
}
export const getUser = () => {
  try { return JSON.parse(localStorage.getItem(USER_KEY)) || null } catch { return null }
}

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.status = status
  }
}

async function req(path, opts = {}) {
  const headers = { 'Content-Type': 'application/json', ...(opts.headers || {}) }
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`
  let r
  try {
    r = await fetch(`${BASE}${path}`, { ...opts, headers })
  } catch (e) {
    console.error(`[Infonix] Network error fetching ${BASE}${path}:`, e)
    throw new ApiError('backend_unreachable', 0)
  }
  const contentType = r.headers.get('content-type') || ''
  // Safe response validation: check status + content-type before .json() so a
  // non-JSON (HTML SPA fallback) response never throws "Unexpected token '<'".
  if (!r.ok) {
    let detail = `API ${r.status}`
    try {
      if (contentType.includes('application/json')) {
        const body = await r.json()
        if (body && body.detail) detail = body.detail
      }
    } catch { /* non-JSON error body */ }
    console.error(`[Infonix] API error ${r.status} for ${BASE}${path} (content-type: ${contentType})`)
    throw new ApiError(detail, r.status)
  }
  if (!contentType.includes('application/json')) {
    // Likely an HTML page (SPA fallback) instead of JSON — log the exact
    // failing URL, status, and content-type for debugging.
    let preview = ''
    try { preview = (await r.text()).slice(0, 200) } catch { /* ignore */ }
    console.error(`[Infonix] Non-JSON response from ${BASE}${path}: status=${r.status} content-type=${contentType} body="${preview}"`)
    throw new ApiError(
      `Expected JSON but received ${contentType || 'unknown content'} from ${BASE}${path} (status ${r.status}). The API route may be falling back to SPA HTML.`,
      r.status
    )
  }
  return r.json()
}

// ---------- Core reads ----------
export const getVideos = (q = '') => req(`/api/videos${q ? `?q=${encodeURIComponent(q)}` : ''}`)
export const getVideo = (id) => req(`/api/videos/${encodeURIComponent(id)}`)
export const getSparks = (q = '') => req(`/api/sparks${q ? `?q=${encodeURIComponent(q)}` : ''}`)
export const getChannels = () => req('/api/channels')
export const getChannel = (name) => req(`/api/channels/${encodeURIComponent(name)}`)
export const getDirectory = () => req('/api/directory')
export const getComments = (id) => req(`/api/comments/${encodeURIComponent(id)}`)
export const getLibrary = (uid) => req(`/api/library/${encodeURIComponent(uid)}`)

// ---------- Writes ----------
export const addComment = (id, text) =>
  req(`/api/comments/${encodeURIComponent(id)}`, { method: 'POST', body: JSON.stringify({ text }) })

export const toggleLike = (kind, id) =>
  req('/api/like', { method: 'POST', body: JSON.stringify({ kind, id }) })

export const toggleSave = (kind, id) =>
  req('/api/save', { method: 'POST', body: JSON.stringify({ kind, id }) })

export const toggleSubscribe = (channelId) =>
  req('/api/subscribe', { method: 'POST', body: JSON.stringify({ channel_id: channelId }) })

export const uploadVideo = (v) => req('/api/studio/videos', { method: 'POST', body: JSON.stringify(v) })
export const uploadSpark = (s) => req('/api/studio/sparks', { method: 'POST', body: JSON.stringify(s) })

// ---------- Paper search ----------
export const searchPapers = (q) => req(`/api/papers/search?q=${encodeURIComponent(q)}`)

// ---------- AI Insights ----------
// The backend returns clearly-labelled DEMO output. We surface that note to
// the UI verbatim — never fabricate citations/timestamps locally.
export const aiSummarize = (payload) => req('/api/ai/summarize', { method: 'POST', body: JSON.stringify(payload) })
export const aiAsk = (payload) => req('/api/ai/ask', { method: 'POST', body: JSON.stringify(payload) })
export const aiFlashcards = (payload) => req('/api/ai/flashcards', { method: 'POST', body: JSON.stringify(payload) })

// ---------- Auth ----------
export const register = (payload) => req('/api/auth/register', { method: 'POST', body: JSON.stringify(payload) })
export const login = (payload) => req('/api/auth/login', { method: 'POST', body: JSON.stringify(payload) })
export const me = () => req('/api/auth/me')
export const logout = () => req('/api/auth/logout', { method: 'POST' })

// ---------- Backend connectivity probe ----------
export async function checkBackend() {
  try {
    const r = await fetch(`${BASE}/`)
    if (!r.ok) return { connected: false }
    const data = await r.json()
    return { connected: true, data }
  } catch {
    return { connected: false }
  }
}

export { BASE }
