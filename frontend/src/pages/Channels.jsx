import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getChannels } from '../api.js'
import { ChannelSkeleton } from '../components/Skeleton.jsx'

export default function Channels() {
  const [channels, setChannels] = useState([])
  const [loading, setLoading] = useState(true)
  const nav = useNavigate()

  useEffect(() => {
    setLoading(true)
    getChannels().then((data) => { setChannels(data); setLoading(false) }).catch(() => setLoading(false))
  }, [])

  return (
    <div>
      <div className="section-head">
        <div>
          <h2>Channels</h2>
          <div className="sub">Slop-free creators · tap for full Directory</div>
        </div>
      </div>
      {loading ? <ChannelSkeleton count={6} /> : (
        <>
          <div className="channel-grid">
            {channels.map((c) => (
              <div className="channel-card" key={c.id} onClick={() => nav(`/channel/${encodeURIComponent(c.name)}`)}>
                <img src={c.avatar} alt={c.name} />
                <div className="ch-name">{c.name}</div>
                <div className="ch-subs">{c.subscribers_str || c.subscribers} subscribers</div>
                <div className="ch-bio">{c.bio}</div>
              </div>
            ))}
          </div>
          <div style={{ marginTop: 24, textAlign: 'center' }}>
            <span className="chip" onClick={() => nav('/directory')}>📚 View full curated directory →</span>
          </div>
        </>
      )}
    </div>
  )
}
