import React, { useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { getVideos } from '../api.js'

export default function Home() {
  const [videos, setVideos] = useState([])
  const [loading, setLoading] = useState(true)
  const [params] = useSearchParams()
  const q = params.get('q') || ''
  const nav = useNavigate()

  useEffect(() => {
    setLoading(true)
    getVideos(q).then((data) => { setVideos(data); setLoading(false) }).catch(() => { setVideos([]); setLoading(false) })
  }, [q])

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
        <h2>{q ? `Results for "${q}"` : '🎬 Recommended — slop-free, just good infotainment'}</h2>
        <span style={{ fontSize: 12, color: 'var(--muted)' }}>✨ Free for everyone</span>
      </div>
      {loading ? <p style={{ color: 'var(--muted)' }}>Loading…</p> : (
        <div className="feed">
          {videos.map((v) => (
            <div className="video-card" key={v.id} onClick={() => nav(`/watch/${v.id}`)}>
              <div className="thumb">
                <img src={v.thumb} alt={v.title} loading="lazy" />
                {v.paper_id && <div className="paper-badge">📄 {v.paper_id}</div>}
                <div className="badge">{v.duration}</div>
              </div>
              <div className="card-meta">
                <div className="card-title">{v.title}</div>
                <div className="card-channel">{v.channel}</div>
                <div className="card-stats">{v.views_str || v.views} views</div>
                <div style={{ marginTop: 6 }}>
                  {(v.tags || []).map((t) => <span className="tag" key={t}>{t}</span>)}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
