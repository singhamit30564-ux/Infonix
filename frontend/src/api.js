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

export const getVideos = (q = '') => req(`/api/videos${q ? `?q=${encodeURIComponent(q)}` : ''}`)
export const getVideo = (id) => req(`/api/videos/${id}`)
export const getSparks = (q = '') => req(`/api/sparks${q ? `?q=${encodeURIComponent(q)}` : ''}`)
export const getChannels = () => req('/api/channels')
export const getChannel = (name) => req(`/api/channels/${encodeURIComponent(name)}`)
export const searchPapers = (q) => req(`/api/papers/search?q=${encodeURIComponent(q)}`)

export const getComments = (id) => req(`/api/comments/${id}`)
export const addComment = (id, text) => req(`/api/comments/${id}`, { method: 'POST', body: JSON.stringify({ user_id: USER_ID, text }) })

export const toggleLike = (kind, id) => req('/api/like', { method: 'POST', body: JSON.stringify({ user_id: USER_ID, kind, id }) })
export const toggleSave = (kind, id) => req('/api/save', { method: 'POST', body: JSON.stringify({ user_id: USER_ID, kind, id }) })
export const toggleSubscribe = (channel_id) => req('/api/subscribe', { method: 'POST', body: JSON.stringify({ user_id: USER_ID, channel_id }) })
export const getLibrary = (uid = USER_ID) => req(`/api/library/${uid}`)

export const uploadVideo = (v) => req('/api/studio/videos', { method: 'POST', body: JSON.stringify({ ...v, user_id: USER_ID }) })
export const uploadSpark = (s) => req('/api/studio/sparks', { method: 'POST', body: JSON.stringify({ ...s, user_id: USER_ID }) })

export const aiSummarize = (payload) => req('/api/ai/summarize', { method: 'POST', body: JSON.stringify(payload) })
export const aiAsk = (payload) => req('/api/ai/ask', { method: 'POST', body: JSON.stringify(payload) })
export const aiFlashcards = (payload) => req('/api/ai/flashcards', { method: 'POST', body: JSON.stringify(payload) })

export { USER_ID }
