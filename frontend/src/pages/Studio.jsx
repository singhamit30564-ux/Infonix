import React, { useState, useEffect } from 'react'
import { uploadVideo, uploadSpark, getChannels, getUser } from '../api.js'

export default function Studio() {
  const [tab, setTab] = useState('video')
  const [channels, setChannels] = useState([])
  const [form, setForm] = useState({ title: '', description: '', tags: '', duration: '', paper_id: '' })
  const [spark, setSpark] = useState({ title: '', duration: '', tags: '' })
  const [done, setDone] = useState(null)
  const [error, setError] = useState('')
  const me = getUser()

  useEffect(() => { getChannels().then(setChannels).catch(() => {}) }, [])

  const set = (k, v) => setForm((p) => ({ ...p, [k]: v }))
  const setS = (k, v) => setSpark((p) => ({ ...p, [k]: v }))

  const guard = (fn) => (e) => {
    e.preventDefault(); setError('')
    if (!me) { setError('Please log in to publish content.'); return }
    fn()
  }

  const onUploadVideo = guard(() => {
    uploadVideo({ ...form, tags: form.tags.split(',').map((t) => t.trim()).filter(Boolean) })
      .then((v) => { setDone(`✅ Saved metadata for "${v.title}". Note: file upload & streaming are not implemented in this prototype build.`); setForm({ title: '', description: '', tags: '', duration: '', paper_id: '' }) })
      .catch((err) => setError(err.message))
  })

  const onUploadSpark = guard(() => {
    uploadSpark({ ...spark, tags: spark.tags.split(',').map((t) => t.trim()).filter(Boolean) })
      .then((s) => { setDone(`✅ Saved spark "${s.title}". Note: file upload & streaming are not implemented in this prototype build.`); setSpark({ title: '', duration: '', tags: '' }) })
      .catch((err) => setError(err.message))
  })

  return (
    <div className="studio">
      <h2>Creator Studio <span className="free-badge">FREE</span></h2>

      {/* Prototype label (fix #2): metadata-only, no real file storage */}
      <div className="prototype-banner">
        🧪 <strong>Prototype:</strong> This Creator Studio stores video/spark <em>metadata only</em>.
        Real file upload and streaming are not implemented in this build. Content you "publish" is
        metadata saved to the database — it is labelled as a prototype and does not represent a
        working upload pipeline.
      </div>

      <div className="free-banner">
        🎬 Publishing metadata is free. No paywall, no cuts, no slop.
      </div>

      <div className="chip-row" style={{ marginBottom: 20 }}>
        <span className={`chip ${tab === 'video' ? 'active' : ''}`} onClick={() => setTab('video')}>📹 Upload Video</span>
        <span className={`chip ${tab === 'spark' ? 'active' : ''}`} onClick={() => setTab('spark')}>⚡ Upload Spark</span>
      </div>

      {error && <div className="free-banner" style={{ background: 'rgba(248,113,113,0.1)', borderColor: 'rgba(248,113,113,0.3)' }}>⚠️ {error}</div>}
      {done && <div className="free-banner" style={{ background: 'rgba(74,222,128,0.1)', borderColor: 'rgba(74,222,128,0.3)' }}>{done}</div>}

      {tab === 'video' ? (
        <form onSubmit={onUploadVideo}>
          <label>Title</label>
          <input value={form.title} onChange={(e) => set('title', e.target.value)} placeholder="An honest, slop-free title" required />

          <label>Description</label>
          <textarea rows={4} value={form.description} onChange={(e) => set('description', e.target.value)} placeholder="What's this about? Add sources you cite." style={{ resize: 'vertical' }} />

          <div className="row">
            <div>
              <label>Duration</label>
              <input value={form.duration} onChange={(e) => set('duration', e.target.value)} placeholder="15:30" className="mono" />
            </div>
            <div>
              <label>Linked Paper (optional)</label>
              <input value={form.paper_id} onChange={(e) => set('paper_id', e.target.value)} placeholder="arXiv:1706.03762" className="mono" />
            </div>
          </div>

          <label>Tags (comma separated)</label>
          <input value={form.tags} onChange={(e) => set('tags', e.target.value)} placeholder="space, physics" />

          <div style={{ marginTop: 20 }}>
            <button className="btn primary" type="submit">📤 Save video metadata (free)</button>
          </div>
        </form>
      ) : (
        <form onSubmit={onUploadSpark}>
          <label>Spark Title</label>
          <input value={spark.title} onChange={(e) => setS('title', e.target.value)} placeholder="One punchy line, zero slop" required />

          <label>Duration</label>
          <input value={spark.duration} onChange={(e) => setS('duration', e.target.value)} placeholder="0:30" className="mono" />

          <label>Tags (comma separated)</label>
          <input value={spark.tags} onChange={(e) => setS('tags', e.target.value)} placeholder="ai, explainer" />

          <div style={{ marginTop: 20 }}>
            <button className="btn primary" type="submit">⚡ Save spark metadata (free)</button>
          </div>
        </form>
      )}
    </div>
  )
}
