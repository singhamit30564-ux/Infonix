import React, { useState, useEffect } from 'react'
import { uploadVideo, uploadSpark, getChannels } from '../api.js'

export default function Studio() {
  const [tab, setTab] = useState('video')
  const [channels, setChannels] = useState([])
  const [form, setForm] = useState({ title: '', description: '', tags: '', duration: '', paper_id: '' })
  const [spark, setSpark] = useState({ title: '', duration: '', tags: '' })
  const [done, setDone] = useState(null)

  useEffect(() => { getChannels().then(setChannels) }, [])

  const set = (k, v) => setForm((p) => ({ ...p, [k]: v }))
  const setS = (k, v) => setSpark((p) => ({ ...p, [k]: v }))

  const onUploadVideo = (e) => {
    e.preventDefault()
    uploadVideo({ ...form, tags: form.tags.split(',').map((t) => t.trim()).filter(Boolean) }).then((v) => {
      setDone(`✅ Published "${v.title}" — free, instantly live. Video ID: ${v.id}`)
      setForm({ title: '', description: '', tags: '', duration: '', paper_id: '' })
    })
  }

  const onUploadSpark = (e) => {
    e.preventDefault()
    uploadSpark({ ...spark, tags: spark.tags.split(',').map((t) => t.trim()).filter(Boolean) }).then((s) => {
      setDone(`✅ Sparked "${s.title}" — free, live in the Spark feed. ID: ${s.id}`)
      setSpark({ title: '', duration: '', tags: '' })
    })
  }

  return (
    <div className="studio">
      <h2>🎬 Creator Studio <span className="free-badge">FREE</span></h2>
      <div className="free-banner">
        🎬 Upload and publish for free. No paywall, no cuts, no slop. Creators keep 100% — Infonix is free for everyone.
      </div>

      <div style={{ display: 'flex', gap: 10, marginBottom: 20 }}>
        <button className={`btn ${tab === 'video' ? 'primary' : ''}`} onClick={() => setTab('video')}>📹 Upload Video</button>
        <button className={`btn ${tab === 'spark' ? 'primary' : ''}`} onClick={() => setTab('spark')}>⚡ Upload Spark</button>
      </div>

      {done && <div className="free-banner" style={{ background: 'rgba(0,200,83,0.1)', borderColor: '#00c853' }}>{done}</div>}

      {tab === 'video' ? (
        <form onSubmit={onUploadVideo}>
          <label>Title</label>
          <input value={form.title} onChange={(e) => set('title', e.target.value)} placeholder="An honest, slop-free title" required />

          <label>Description</label>
          <textarea rows={4} value={form.description} onChange={(e) => set('description', e.target.value)} placeholder="What's this about? Add sources you cite." />

          <div className="row">
            <div>
              <label>Duration</label>
              <input value={form.duration} onChange={(e) => set('duration', e.target.value)} placeholder="e.g. 15:30" />
            </div>
            <div>
              <label>Linked Paper (optional)</label>
              <input value={form.paper_id} onChange={(e) => set('paper_id', e.target.value)} placeholder="e.g. arXiv:1706.03762" />
            </div>
          </div>

          <label>Tags (comma separated)</label>
          <input value={form.tags} onChange={(e) => set('tags', e.target.value)} placeholder="space, physics" />

          <div style={{ marginTop: 20 }}>
            <button className="btn primary" type="submit">📤 Publish video (free)</button>
          </div>
        </form>
      ) : (
        <form onSubmit={onUploadSpark}>
          <label>Spark Title</label>
          <input value={spark.title} onChange={(e) => setS('title', e.target.value)} placeholder="One punchy line, zero slop" required />

          <label>Duration</label>
          <input value={spark.duration} onChange={(e) => setS('duration', e.target.value)} placeholder="0:30" />

          <label>Tags (comma separated)</label>
          <input value={spark.tags} onChange={(e) => setS('tags', e.target.value)} placeholder="ai, explainer" />

          <div style={{ marginTop: 20 }}>
            <button className="btn primary" type="submit">⚡ Publish spark (free)</button>
          </div>
        </form>
      )}
    </div>
  )
}
