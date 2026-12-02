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
  const [playing, setPlaying] = useState(null)
  const [sparkVideoLoading, setSparkVideoLoading] = useState(true)
  const [sparkVideoErr, setSparkVideoErr] = useState('')
  const me = getUser()

  useEffect(() => {
    setLoading(true); setError('')
    getSparks().then((data) => { setSparks(data); setLoading(false) })
      .catch((err) => { setError(err.message || 'Failed to load sparks'); setLoading(false) })
  }, [])

  // Lock body scroll while the spark player modal is open.
  useEffect(() => {
    if (!playing) return
    const prev = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    return () => { document.body.style.overflow = prev }
  }, [playing])

  // Reset spark video state whenever a different spark opens.
  useEffect(() => {
    if (!playing) return
    setSparkVideoLoading(true)
    setSparkVideoErr('')
  }, [playing])

  const onLike = (s) => { if (!me) return; toggleLike('spark', s.id).then((r) => setLiked((p) => ({ ...p, [s.id]: r.liked }))) }
  const onSave = (s) => { if (!me) return; toggleSave('spark', s.id).then((r) => setSaved((p) => ({ ...p, [s.id]: r.saved }))) }

  return (
    <div>
      <div className="section-head">
        <div>
          <h2><span style={{ background: 'var(--brand-grad)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>⚡ Sparks</span></h2>
          <div className="sub">Short, sharp, zero slop — tap to play</div>
        </div>
      </div>
      <div className="sparks-page">
        {loading ? <SparkSkeleton count={3} /> : error ? <ErrorState message={error} /> : (
          <div className="spark-column">
            {sparks.map((s) => (
              <div className="spark-card" key={s.id}>
                <div className="spark-thumb" onClick={() => s.video_url && setPlaying(s)} style={{ cursor: s.video_url ? 'pointer' : 'default' }}>
                  <img src={s.thumb} alt={s.title} />
                  <div className="play-overlay">▶</div>
                </div>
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

      {/* Spark playback modal */}
      {playing && (
        <div className="spark-modal" onClick={() => setPlaying(null)}>
          <div className="spark-modal-inner" onClick={(e) => e.stopPropagation()}>
            <div className="spark-modal-head">
              <strong>{playing.title}</strong>
              <span className="mono" style={{ color: 'var(--muted)' }}>{playing.creator} · {playing.duration}</span>
              <button className="spark-close" onClick={() => setPlaying(null)}>✕</button>
            </div>
            {(playing.tags || []).includes('demo') && (
              <div style={{
                background: 'rgba(251,191,36,0.12)', color: '#fbbf24', fontSize: 11, fontWeight: 700,
                padding: '4px 10px', borderRadius: 999, letterSpacing: '0.04em',
                border: '1px solid rgba(251,191,36,0.4)', textAlign: 'center',
              }}>DEMO CLIP — placeholder playback</div>
            )}
            <video
              key={playing.id}
              src={playing.video_url}
              poster={playing.thumb}
              controls
              autoPlay
              muted
              playsInline
              preload="metadata"
              onLoadedData={() => { setSparkVideoLoading(false); setSparkVideoErr('') }}
              onError={() => { setSparkVideoLoading(false); setSparkVideoErr('This spark video could not be loaded. Check your connection and try again.') }}
              style={{ width: '100%', maxHeight: '70vh', background: '#000', borderRadius: 'var(--radius)' }}
            />
            {sparkVideoLoading && (
              <div style={{ display: 'flex', justifyContent: 'center' }}>
                <div className="spinner" />
              </div>
            )}
            {sparkVideoErr && (
              <div style={{ color: '#fca5a5', fontSize: 14, textAlign: 'center', padding: 12 }}>⚠️ {sparkVideoErr}</div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
