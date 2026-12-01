import React, { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getChannel, toggleSubscribe } from '../api.js'

export default function Channel() {
  const { name } = useParams()
  const nav = useNavigate()
  const [channel, setChannel] = useState(null)
  const [subscribed, setSubscribed] = useState(false)
  const [subCount, setSubCount] = useState(0)

  useEffect(() => {
    getChannel(name).then((c) => {
      setChannel(c)
      setSubCount(c.subscribers)
    })
  }, [name])

  if (!channel) return <p style={{ color: 'var(--muted)' }}>Loading…</p>

  const onSubscribe = () => toggleSubscribe(channel.id).then((r) => { setSubscribed(r.subscribed); setSubCount(r.subscribers || 0) })

  return (
    <div>
      <div className="channel-header">
        <img src={channel.avatar} alt={channel.name} />
        <div style={{ flex: 1 }}>
          <h2>{channel.name}</h2>
          <div className="ch-subs">{subCount > 0 ? `${subCount.toLocaleString()} subscribers` : '0 subscribers'}</div>
          <div className="ch-bio">{channel.bio}</div>
          <div className="actions" style={{ marginTop: 12 }}>
            <button className={`btn ${subscribed ? 'primary' : ''}`} onClick={onSubscribe}>
              {subscribed ? '✓ Subscribed' : '+ Subscribe (free)'}
            </button>
          </div>
        </div>
      </div>

      <h3 style={{ marginBottom: 16 }}>Videos</h3>
      <div className="feed">
        {channel.videos?.length ? channel.videos.map((v) => (
          <div className="video-card" key={v.id} onClick={() => nav(`/watch/${v.id}`)}>
            <div className="thumb">
              <img src={v.thumb} alt={v.title} loading="lazy" />
              {v.paper_id && <div className="paper-badge">📄 {v.paper_id}</div>}
              <div className="badge">{v.duration}</div>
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
