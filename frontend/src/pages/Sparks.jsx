import React, { useEffect, useState } from 'react'
import { getSparks, toggleLike, toggleSave, getUser } from '../api.js'
import { SparkSkeleton } from '../components/Skeleton.jsx'
import { ErrorState } from '../components/State.jsx'

export default function Sparks() {
  const [sparks, setSparks] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [liked, setLiked] = useState({})
  const [saved, setSaved] = useState({})
  const me = getUser()

  useEffect(() => {
    setLoading(true); setError('')
    getSparks().then((data) => { setSparks(data); setLoading(false) })
      .catch((err) => { setError(err.message || 'Failed to load sparks'); setLoading(false) })
  }, [])

  const onLike = (s) => { if (!me) return; toggleLike('spark', s.id).then((r) => setLiked((p) => ({ ...p, [s.id]: r.liked }))) }
  const onSave = (s) => { if (!me) return; toggleSave('spark', s.id).then((r) => setSaved((p) => ({ ...p, [s.id]: r.saved }))) }

  return (
    <div>
      <div className="section-head">
        <div>
          <h2><span style={{ background: 'var(--brand-grad)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>⚡ Sparks</span></h2>
          <div className="sub">Short, sharp, zero slop</div>
        </div>
      </div>
      <div className="sparks-page">
        {loading ? <SparkSkeleton count={3} /> : error ? <ErrorState message={error} /> : (
          <div className="spark-column">
            {sparks.map((s) => (
              <div className="spark-card" key={s.id}>
                <img src={s.thumb} alt={s.title} />
                <div className="grad" />
                <div className="spark-actions">
                  <button onClick={() => onLike(s)} style={{ fontSize: 20 }}>{liked[s.id] ? '❤️' : '🤍'}</button>
                  <button onClick={() => onSave(s)} style={{ fontSize: 18 }}>{saved[s.id] ? '⭐' : '☆'}</button>
                  <button>💬</button>
                  <button>↗</button>
                </div>
                <div className="spark-content">
                  <div className="spark-title">{s.title}</div>
                  <div className="spark-creator">{s.creator} · {s.likes_str || s.likes} likes · <span className="mono">{s.duration}</span></div>
                  <div style={{ marginTop: 8 }}>
                    {(s.tags || []).map((t) => <span className="chip" key={t} style={{ cursor: 'default', padding: '3px 10px', fontSize: 11 }}>{t}</span>)}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
      {!me && !loading && !error && <p style={{ color: 'var(--muted)', fontSize: 13, marginTop: 12 }}>Log in to like or save sparks.</p>}
    </div>
  )
}
