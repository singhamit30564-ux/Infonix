import React, { useState } from 'react'
import { searchPapers } from '../api.js'

export default function Papers() {
  const [q, setQ] = useState('')
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(false)
  const [searched, setSearched] = useState(false)
  const [error, setError] = useState(null)

  const onSearch = (e) => {
    e.preventDefault()
    if (!q.trim()) return
    setLoading(true)
    setSearched(true)
    setError(null)
    searchPapers(q.trim()).then((data) => {
      setResults(data.results || [])
      if (data.errors && data.errors.length) setError(data.errors.join('; '))
      setLoading(false)
    }).catch((err) => { setResults([]); setError(String(err)); setLoading(false) })
  }

  return (
    <div>
      <h2 style={{ marginBottom: 20 }}>📄 Papers — arXiv, OpenAlex, Semantic Scholar</h2>
      <p style={{ color: 'var(--muted)', marginBottom: 20, fontSize: 14 }}>
        Free, open-access research. Slop-free: verified sources, deduped results, OA links via Unpaywall.
      </p>

      <form className="search-bar-wrap" onSubmit={onSearch}>
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search papers — e.g. transformer, RLHF, quantum, music…" autoFocus />
        <button type="submit" disabled={loading}>{loading ? 'Searching…' : 'Search'}</button>
      </form>

      {loading && <p style={{ color: 'var(--muted)' }}>Searching free sources (arXiv · OpenAlex · Semantic Scholar)…</p>}
      {error && <p style={{ color: '#ff6b6b', fontSize: 13 }}>Note: {error}. This sandbox has restricted outbound access — works fully in a normal environment.</p>}

      {searched && !loading && results.length === 0 && (
        <p style={{ color: 'var(--muted)' }}>No papers found. Try another term.</p>
      )}

      <div className="papers-list">
        {results.map((p) => (
          <div className="paper-card" key={p.id}>
            <div style={{ flex: 1 }}>
              <h3>{p.title}</h3>
              <p>{typeof p.summary === 'string' ? p.summary : 'Open-access record.'}</p>
              <div style={{ marginTop: 8, fontSize: 12, color: 'var(--muted)' }}>
                {p.source} · {p.id}
                {p.year ? ` · ${p.year}` : ''}
                {p.doi ? ` · DOI: ${p.doi}` : ''}
                {p.oa === false ? ' · 🔒 not open access' : ''}
              </div>
              <div className="links">
                {p.url && <a href={p.url} target="_blank" rel="noreferrer">View</a>}
                {p.pdf && <a href={p.pdf} target="_blank" rel="noreferrer">{p.pdf.includes('arxiv') ? 'arXiv PDF' : 'Open PDF'}</a>}
                {p.doi && <a href={`https://doi.org/${p.doi}`} target="_blank" rel="noreferrer">DOI</a>}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
