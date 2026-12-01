import React, { useEffect, useState } from 'react'
import { getSparks, toggleLike, toggleSave } from '../api.js'

export default function Sparks() {
  const [sparks, setSparks] = useState([])
  const [liked, setLiked] = useState({})
  const [saved, setSaved] = useState({})

  useEffect(() => { getSparks().then(setSparks) }, [])

  const onLike = (s) => toggleLike('spark', s.id).then((r) => { setLiked((p) => ({ ...p, [s.id]: r.liked })); })
  const onSave = (s) => toggleSave('spark', s.id).then((r) => { setSaved((p) => ({ ...p, [s.id]: r.saved })); })

  return (
    <div className="sparks-page">
      <div className="spark-column">
        <h3 style={{ marginBottom: 16, color: 'var(--muted)' }}>
          <span className="spark-icon">⚡ Sparks</span> — short, sharp, zero slop. Tap to like & save.
        </h3>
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
              <div className="spark-creator">{s.creator} · {s.likes_str || s.likes} likes · {s.duration}</div>
              <div style={{ marginTop: 8 }}>
                {(s.tags || []).map((t) => <span className="tag" key={t}>{t}</span>)}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
