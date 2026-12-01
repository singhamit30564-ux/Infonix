import React, { useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { getVideos } from '../api.js'
import { FeedSkeleton } from '../components/Skeleton.jsx'
import { ErrorState } from '../components/State.jsx'

export default function Home() {
  const [videos, setVideos] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [params] = useSearchParams()
  const q = params.get('q') || ''
  const nav = useNavigate()

  useEffect(() => {
    setLoading(true); setError(''); setVideos([])
    getVideos(q).then((data) => { setVideos(data); setLoading(false) })
      .catch((err) => { setError(err.message || 'Failed to load videos'); setLoading(false) })
  }, [q])

  return (
    <div>
      <div className="section-head">
        <div>
          <h2>{q ? `Results for "${q}"` : 'Recommended'}</h2>
          <div className="sub">{q ? 'Slop-free matches' : 'Slop-free infotainment, curated for curiosity'}</div>
        </div>
        {!q && <span className="chip active" style={{ cursor: 'default' }}>✨ Free</span>}
      </div>
      {loading ? <FeedSkeleton count={6} /> : error ? <ErrorState message={error} /> : (
        <div className="feed">
          {videos.map((v) => (
            <div className="video-card" key={v.id} onClick={() => nav(`/watch/${v.id}`)}>
              <div className="thumb">
                <img src={v.thumb} alt={v.title} loading="lazy" />
                {v.paper_id && <div className="paper-badge mono">📄 {v.paper_id}</div>}
                <div className="badge mono">{v.duration}</div>
              </div>
              <div className="card-meta">
                <div className="card-title">{v.title}</div>
                <div className="card-channel">{v.channel}</div>
                <div className="card-stats">{v.views_str || v.views} views</div>
                <div style={{ marginTop: 6 }}>
                  {(v.tags || []).map((t) => <span className="chip" key={t} style={{ cursor: 'default', padding: '3px 10px', fontSize: 11 }}>{t}</span>)}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
