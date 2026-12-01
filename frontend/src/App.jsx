import React, { useState } from 'react'
import { Routes, Route, NavLink, useNavigate } from 'react-router-dom'
import Home from './pages/Home.jsx'
import Watch from './pages/Watch.jsx'
import Sparks from './pages/Sparks.jsx'
import Papers from './pages/Papers.jsx'
import Channels from './pages/Channels.jsx'
import Channel from './pages/Channel.jsx'
import Studio from './pages/Studio.jsx'
import Library from './pages/Library.jsx'
import Directory from './pages/Directory.jsx'
import { USER_ID, setUser } from './api.js'

const NAV = [
  { to: '/', label: 'Home', icon: '🏠', end: true },
  { to: '/sparks', label: 'Sparks', icon: '⚡' },
  { to: '/papers', label: 'Papers', icon: '📄' },
  { to: '/channels', label: 'Channels', icon: '📺' },
  { to: '/library', label: 'Library', icon: '📚' },
]

export default function App() {
  const [search, setSearch] = useState('')
  const nav = useNavigate()
  const [me, setMe] = useState(USER_ID)
  const [focus, setFocus] = useState(false)

  const onSearch = (e) => {
    e.preventDefault()
    if (search.trim()) nav(`/?q=${encodeURIComponent(search.trim())}`)
  }

  const onLogin = () => {
    const id = `u_${Math.random().toString(36).slice(2, 8)}`
    setUser(id)
    setMe(id)
  }

  return (
    <div className={`app ${focus ? 'focus-mode' : ''}`}>
      {/* ===== Minimal Top Bar: Logo + Search + Focus ===== */}
      <header className="topbar">
        <div className="logo" onClick={() => nav('/')}>Infonix</div>
        <form className="searchbar" onSubmit={onSearch}>
          <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search videos, sparks, papers…" />
          <button type="submit">Search</button>
        </form>
        <div className="topbar-right">
          <button className={`icon-btn ${focus ? 'active' : ''}`} onClick={() => setFocus((f) => !f)} title="Focus Mode — hide navigation">
            {focus ? '✕' : '⛶'} Focus
          </button>
          <button className="icon-btn" onClick={() => nav('/studio')} title="Create">🎬</button>
          <button className="icon-btn sm" onClick={onLogin} title="Free account">
            {me === 'u_demo' ? '👤' : `👤 ${me.slice(0, 5)}`}
          </button>
        </div>
      </header>

      <main className="main">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/watch/:id" element={<Watch />} />
          <Route path="/sparks" element={<Sparks />} />
          <Route path="/papers" element={<Papers />} />
          <Route path="/channels" element={<Channels />} />
          <Route path="/directory" element={<Directory />} />
          <Route path="/channel/:name" element={<Channel />} />
          <Route path="/studio" element={<Studio />} />
          <Route path="/library" element={<Library />} />
        </Routes>
      </main>

      {/* ===== Fixed Bottom Navigation (native-app tab bar) ===== */}
      <nav className="bottomnav">
        {NAV.map((n) => (
          <NavLink key={n.to} to={n.to} end={n.end} className={({ isActive }) => isActive ? 'active' : ''}>
            <span className="nav-ico">{n.icon}</span>
            <span>{n.label}</span>
          </NavLink>
        ))}
      </nav>
    </div>
  )
}
