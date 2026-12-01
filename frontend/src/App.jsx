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

export default function App() {
  const [search, setSearch] = useState('')
  const nav = useNavigate()
  const [me, setMe] = useState(USER_ID)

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
    <div className="app">
      <header className="topbar">
        <div className="logo">Info<span>nix</span></div>
        <nav className="nav">
          <NavLink to="/" end className={({ isActive }) => isActive ? 'active' : ''}>Home</NavLink>
          <NavLink to="/sparks" className={({ isActive }) => isActive ? 'active' : ''}><span className="spark-icon">⚡</span> Sparks</NavLink>
          <NavLink to="/papers" className={({ isActive }) => isActive ? 'active' : ''}>Papers</NavLink>
          <NavLink to="/channels" className={({ isActive }) => isActive ? 'active' : ''}>Channels</NavLink>
          <NavLink to="/directory" className={({ isActive }) => isActive ? 'active' : ''}>📚 Directory</NavLink>
          <NavLink to="/studio" className={({ isActive }) => isActive ? 'active' : ''}>🎬 Studio</NavLink>
          <NavLink to="/library" className={({ isActive }) => isActive ? 'active' : ''}>📚 Library</NavLink>
        </nav>
        <form className="searchbar" onSubmit={onSearch}>
          <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search videos, sparks, papers…" />
          <button type="submit">Search</button>
        </form>
        <button className="btn" onClick={onLogin} title="Free account — no sign-up needed for demo">
          {me === 'u_demo' ? '👤 Sign in (free)' : `👤 ${me}`}
        </button>
      </header>

      <div className="layout">
        <aside className="sidebar">
          <NavLink to="/" end className={({ isActive }) => isActive ? 'active' : ''}>🏠 Home</NavLink>
          <NavLink to="/sparks" className={({ isActive }) => isActive ? 'active' : ''}>⚡ Sparks</NavLink>
          <NavLink to="/papers" className={({ isActive }) => isActive ? 'active' : ''}>📄 Papers</NavLink>
          <NavLink to="/papers" className={({ isActive }) => isActive ? 'active' : ''}>🔬 arXiv</NavLink>
          <NavLink to="/channels" className={({ isActive }) => isActive ? 'active' : ''}>📺 Channels</NavLink>
          <NavLink to="/directory" className={({ isActive }) => isActive ? 'active' : ''}>📚 Directory</NavLink>
          <NavLink to="/studio" className={({ isActive }) => isActive ? 'active' : ''}>🎬 Create</NavLink>
          <NavLink to="/library" className={({ isActive }) => isActive ? 'active' : ''}>⭐ Library</NavLink>
        </aside>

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
      </div>
    </div>
  )
}
