import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getDirectory, toggleSubscribe } from '../api.js'
import { ChannelSkeleton } from '../components/Skeleton.jsx'

export default function Directory() {
  const [dir, setDir] = useState(null)
  const [loading, setLoading] = useState(true)
  const [query, setQuery] = useState('')
  const [cat, setCat] = useState('All')
  const [subs, setSubs] = useState(() => JSON.parse(localStorage.getItem('infonix_subs') || '[]'))
  const nav = useNavigate()

  useEffect(() => {
    setLoading(true)
    getDirectory().then((d) => { setDir(d); setLoading(false) }).catch(() => setLoading(false))
  }, [])

  const categories = dir ? ['All', ...dir.categories.map((g) => g.category)] : []

  const toggleSub = (id) => {
    const next = subs.includes(id) ? subs.filter((x) => x !== id) : [...subs, id]
    setSubs(next)
    localStorage.setItem('infonix_subs', JSON.stringify(next))
    toggleSubscribe(id).catch(() => {})
  }

  const filtered = dir
    ? dir.categories
        .filter((g) => cat === 'All' || g.category === cat)
        .map((g) => ({
          ...g,
          channels: g.channels.filter((c) => {
            if (!query.trim()) return true
            const q = query.toLowerCase()
            return c.name.toLowerCase().includes(q) || c.handle.toLowerCase().includes(q) || (c.bio || '').toLowerCase().includes(q)
          }),
        }))
        .filter((g) => g.channels.length > 0)
    : []

  return (
    <div>
      <div className="section-head">
        <div>
          <h2>Curated Directory</h2>
          <div className="sub">
            {dir ? `${dir.total} high-signal creators across ${dir.categories.length} fields` : 'Loading curated channels…'}
            {dir?.youtube_enriched && <span style={{ color: 'var(--good)' }}> · live stats</span>}
          </div>
        </div>
      </div>

      <div className="search-bar-wrap" style={{ marginBottom: 16 }}>
        <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search by name, handle, or topic…" />
      </div>

      <div className="chip-row" style={{ marginBottom: 24 }}>
        {categories.map((c) => (
          <span key={c} className={`chip ${cat === c ? 'active' : ''}`} onClick={() => setCat(c)}>{c}</span>
        ))}
      </div>

      {loading ? (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 40 }}>
          {[0, 1, 2].map((i) => <ChannelSkeleton key={i} count={4} />)}
        </div>
      ) : (
        filtered.map((group) => (
          <div key={group.category} style={{ marginBottom: 40 }}>
            <h3 style={{ marginBottom: 16, color: 'var(--brand-2)' }}>{group.category}</h3>
            <div className="channel-grid">
              {group.channels.map((c) => {
                const isSub = subs.includes(c.id)
                return (
                  <div className="channel-card" key={c.id}>
                    <img src={c.avatar} alt={c.name} onClick={() => nav(`/channel/${encodeURIComponent(c.name)}`)} style={{ cursor: 'pointer' }} />
                    <div className="ch-name" onClick={() => nav(`/channel/${encodeURIComponent(c.name)}`)} style={{ cursor: 'pointer' }}>{c.name}</div>
                    <div style={{ fontSize: 12, color: 'var(--brand-2)', marginTop: 2, fontFamily: 'var(--mono)' }}>{c.handle}</div>
                    <div className="ch-subs">{c.subscribers_str || c.subscribers} subscribers</div>
                    <div className="ch-bio">{c.bio}</div>
                    <button className={`btn ${isSub ? 'primary' : ''}`} style={{ marginTop: 10, width: '100%' }} onClick={() => toggleSub(c.id)}>
                      {isSub ? '✓ Subscribed' : '+ Subscribe'}
                    </button>
                  </div>
                )
              })}
            </div>
          </div>
        ))
      )}
    </div>
  )
}
