import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getLibrary, getUser } from '../api.js'
import { ChannelSkeleton, FeedSkeleton } from '../components/Skeleton.jsx'
import { ErrorState } from '../components/State.jsx'

export default function Library() {
  const [lib, setLib] = useState({ saved: [], subscriptions: [] })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const nav = useNavigate()
  const me = getUser()

  useEffect(() => {
    setLoading(true); setError('')
    // Library requires an authenticated user; the backend rejects anonymous access.
    if (!me) { setError('Log in to view your library.'); setLoading(false); return }
    getLibrary(me.id).then((d) => { setLib(d); setLoading(false) })
      .catch((err) => { setError(err.message || 'Failed to load library'); setLoading(false) })
  }, [])

  return (
    <div>
      <div className="section-head">
        <div>
          <h2>Library</h2>
          <div className="sub">Your free, private collection</div>
        </div>
      </div>

      {loading ? (
        <>
          <div className="lib-section">
            <h3>⭐ Saved</h3>
            <FeedSkeleton count={4} />
          </div>
          <div className="lib-section">
            <h3>📺 Subscriptions</h3>
            <ChannelSkeleton count={4} />
          </div>
        </>
      ) : error ? <ErrorState message={error} /> : (
        <>
          <div className="lib-section">
            <h3>⭐ Saved</h3>
            {lib.saved?.length ? (
              <div className="lib-grid">
                {lib.saved.map((s) => (
                  <div className="lib-item" key={s.id} onClick={() => s.kind === 'spark' ? nav('/sparks') : nav(`/watch/${s.id}`)}>
                    <div className="li-kind">{s.kind === 'spark' ? '⚡ Spark' : '📹 Video'}</div>
                    <div className="thumb" style={{ aspectRatio: s.kind === 'spark' ? '9/16' : '16/9' }}>
                      <img src={s.thumb} alt={s.title} />
                    </div>
                    <div className="card-title" style={{ marginTop: 8 }}>{s.title}</div>
                  </div>
                ))}
              </div>
            ) : <p style={{ color: 'var(--muted)' }}>Nothing saved yet. Tap ⭐ on any video or spark.</p>}
          </div>

          <div className="lib-section">
            <h3>📺 Subscriptions</h3>
            {lib.subscriptions?.length ? (
              <div className="channel-grid">
                {lib.subscriptions.map((c) => (
                  <div className="channel-card" key={c.id} onClick={() => nav(`/channel/${encodeURIComponent(c.name)}`)}>
                    <img src={c.avatar} alt={c.name} />
                    <div className="ch-name">{c.name}</div>
                    <div className="ch-subs">{c.subscribers_str || c.subscribers} subs</div>
                  </div>
                ))}
              </div>
            ) : <p style={{ color: 'var(--muted)' }}>No subscriptions yet. Subscribe to channels for free.</p>}
          </div>
        </>
      )}
    </div>
  )
}
