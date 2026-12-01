import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getChannels } from '../api.js'

export default function Channels() {
  const [channels, setChannels] = useState([])
  const nav = useNavigate()

  useEffect(() => { getChannels().then(setChannels) }, [])

  return (
    <div>
      <h2 style={{ marginBottom: 20 }}>📺 Channels — slop-free creators</h2>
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
    </div>
  )
}
