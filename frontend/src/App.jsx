import React, { useEffect, useState } from 'react'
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
import { getUser, setAuth, clearAuth, register, login, checkBackend, ApiError } from './api.js'

const NAV = [
  { to: '/', label: 'Home', icon: '🏠', end: true },
  { to: '/sparks', label: 'Sparks', icon: '⚡' },
  { to: '/papers', label: 'Papers', icon: '📄' },
  { to: '/channels', label: 'Channels', icon: '📺' },
  { to: '/library', label: 'Library', icon: '📚' },
]

function AuthPanel({ onClose }) {
  const [mode, setMode] = useState('login')
  const [email, setEmail] = useState('')
  const [name, setName] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')

  const submit = (e) => {
    e.preventDefault()
    setError('')
    const payload = { email, password }
    if (mode === 'register') payload.name = name
    const fn = mode === 'register' ? register : login
    fn(payload).then((res) => {
      setAuth(res.token, res.user)
      onClose()
    }).catch((err) => setError(err.message || 'Authentication failed'))
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <h3>{mode === 'register' ? 'Create free account' : 'Log in'} <span className="free-badge">FREE</span></h3>
        <form onSubmit={submit}>
          {mode === 'register' && (
            <>
              <label>Name</label>
              <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Your name" />
            </>
          )}
          <label>Email</label>
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@example.com" required />
          <label>Password</label>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="At least 8 characters" required />
          {error && <div className="free-banner" style={{ background: 'rgba(248,113,113,0.1)', borderColor: 'rgba(248,113,113,0.3)' }}>⚠️ {error}</div>}
          <button className="btn primary" type="submit" style={{ marginTop: 12, width: '100%' }}>
            {mode === 'register' ? 'Sign up (free)' : 'Log in'}
          </button>
        </form>
        <div style={{ marginTop: 12, fontSize: 13, color: 'var(--muted)' }}>
          {mode === 'register' ? 'Already have an account?' : "No account yet?"}
          <a onClick={() => setMode(mode === 'register' ? 'login' : 'register')} style={{ color: 'var(--brand-2)', cursor: 'pointer', marginLeft: 6 }}>
            {mode === 'register' ? 'Log in' : 'Sign up'}
          </a>
        </div>
      </div>
    </div>
  )
}

export default function App() {
  const [search, setSearch] = useState('')
  const nav = useNavigate()
  const [me, setMe] = useState(getUser())
  const [focus, setFocus] = useState(false)
  const [showAuth, setShowAuth] = useState(false)
  const [backend, setBackend] = useState({ connected: null, checked: false })

  // Probe backend connectivity honestly on load (fix #3: no silent mock).
  useEffect(() => {
    let alive = true
    checkBackend().then((r) => { if (alive) setBackend({ connected: r.connected, checked: true }) })
    return () => { alive = false }
  }, [])

  const onSearch = (e) => {
    e.preventDefault()
    if (search.trim()) nav(`/?q=${encodeURIComponent(search.trim())}`)
  }

  const onLogout = () => { clearAuth(); setMe(null) }

  return (
    <div className={`app ${focus ? 'focus-mode' : ''}`}>
      {/* Backend status banner — honest about connectivity, no fake data */}
      {backend.checked && !backend.connected && (
        <div className="backend-banner">
          ⚠️ Infonix backend is not reachable. The site will show real error states —
          set <span className="mono">VITE_API_URL</span> to your backend URL and ensure it is running.
        </div>
      )}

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
          <button className="icon-btn sm" onClick={() => (me ? onLogout() : setShowAuth(true))} title={me ? 'Log out' : 'Free account'}>
            {me ? `👤 ${(me.name || me.email).slice(0, 10)}` : '👤'}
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

      {showAuth && <AuthPanel onClose={() => { setShowAuth(false); setMe(getUser()) }} />}
    </div>
  )
}
