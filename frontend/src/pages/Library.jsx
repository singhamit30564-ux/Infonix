import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getLibrary, USER_ID } from '../api.js'
import { ChannelSkeleton, FeedSkeleton } from '../components/Skeleton.jsx'

export default function Library() {
  const [lib, setLib] = useState({ saved: [], subscriptions: [] })
  const [loading, setLoading] = useState(true)
  const nav = useNavigate()

  useEffect(() => {
    setLoading(true)
    getLibrary(USER_ID).then((d) => { setLib(d); setLoading(false) }).catch(() => setLoading(false))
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
      ) : (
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
