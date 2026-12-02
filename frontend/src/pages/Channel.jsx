import React, { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getChannel, toggleSubscribe, getUser } from '../api.js'
import { FeedSkeleton } from '../components/Skeleton.jsx'
import { ErrorState } from '../components/State.jsx'

export default function Channel() {
  const { name } = useParams()
  const nav = useNavigate()
  const [channel, setChannel] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [subscribed, setSubscribed] = useState(false)
  const [subCount, setSubCount] = useState(0)
  const me = getUser()

  useEffect(() => {
    setLoading(true); setChannel(null); setError('')
    getChannel(name).then((c) => {
      setChannel(c)
      if (c) setSubCount(c.subscribers)
      setLoading(false)
    }).catch((err) => { setError(err.message || 'Failed to load channel'); setLoading(false) })
  }, [name])

  if (loading) {
    return (
      <div>
        <div style={{ display: 'flex', gap: 20, alignItems: 'center', marginBottom: 24, paddingBottom: 24, borderBottom: '1px solid var(--border)' }}>
          <div className="skel" style={{ width: 96, height: 96, borderRadius: '50%' }} />
          <div style={{ flex: 1 }}>
            <div className="skel skel-line w-60" style={{ height: 24 }} />
            <div className="skel skel-line w-40" style={{ marginTop: 10 }} />
          </div>
        </div>
        <FeedSkeleton count={4} />
      </div>
    )
  }
  if (error) return <ErrorState message={error} />
  if (!channel) return <p style={{ color: 'var(--muted)' }}>Channel not found.</p>

  const onSubscribe = () => {
    if (!me) { setError('Log in to subscribe.'); return }
    toggleSubscribe(channel.id).then((r) => { setSubscribed(r.subscribed); setSubCount(r.subscribers || 0) })
      .catch((err) => setError(err.message))
  }

  return (
    <div>
      <div className="channel-header">
        <img src={channel.avatar} alt={channel.name} />
        <div style={{ flex: 1 }}>
          <h2>{channel.name}</h2>
          {channel.handle && <div className="ch-subs mono" style={{ color: 'var(--brand-2)' }}>{channel.handle}</div>}
          <div className="ch-subs">{subCount > 0 ? `${subCount.toLocaleString()} subscribers` : '0 subscribers'}</div>
          <div className="ch-bio">{channel.bio}</div>
          {error && <div className="ai-note" style={{ color: '#fca5a5' }}>⚠️ {error}</div>}
          <div className="actions" style={{ marginTop: 12 }}>
            <button className={`btn ${subscribed ? 'primary' : ''}`} onClick={onSubscribe}>
              {subscribed ? '✓ Subscribed' : '+ Subscribe (free)'}
            </button>
          </div>
        </div>
      </div>

      <h3 style={{ marginBottom: 16, letterSpacing: '-0.02em' }}>Videos</h3>
      <div className="feed">
        {channel.videos?.length ? channel.videos.map((v) => (
          <div className="video-card" key={v.id} onClick={() => nav(`/watch/${v.id}`)}>
            <div className="thumb">
              <img src={v.thumb} alt={v.title} loading="lazy" />
              {v.paper_id && <div className="paper-badge mono">📄 {v.paper_id}</div>}
              <div className="badge mono">{v.duration}</div>
            </div>
            <div className="card-meta">
              <div className="card-title">{v.title}</div>
              <div className="card-stats">{v.views_str || v.views} views</div>
            </div>
          </div>
        )) : <p style={{ color: 'var(--muted)' }}>No videos yet.</p>}
      </div>
    </div>
  )
}
