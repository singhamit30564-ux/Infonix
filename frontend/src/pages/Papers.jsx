import React, { useState } from 'react'
import { searchPapers } from '../api.js'

export default function Papers() {
  const [q, setQ] = useState('')
  const [papers, setPapers] = useState([])
  const [loading, setLoading] = useState(false)
  const [searched, setSearched] = useState(false)

  const onSearch = (e) => {
    e.preventDefault()
    if (!q.trim()) return
    setLoading(true)
    setSearched(true)
    searchPapers(q.trim()).then((data) => {
      setPapers((data.papers || []).map((p) => ({
        ...p,
        authors: Array.isArray(p.authors) ? p.authors : [],
      })))
      setLoading(false)
    }).catch(() => { setPapers([]); setLoading(false) })
  }

  return (
    <div>
      <h2 style={{ marginBottom: 20 }}>📄 Papers — OpenAlex, Semantic Scholar, arXiv</h2>
      <p style={{ color: 'var(--muted)', marginBottom: 20, fontSize: 14 }}>
        Free, open-access research. Slop-free: verified sources, deduped results, PDFs enriched via Unpaywall.
      </p>

      <form className="search-bar-wrap" onSubmit={onSearch}>
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search papers — e.g. transformer, RLHF, quantum, music…" autoFocus />
        <button type="submit" disabled={loading}>{loading ? 'Searching…' : 'Search'}</button>
      </form>

      {loading && <p style={{ color: 'var(--muted)' }}>Searching free sources (OpenAlex · Semantic Scholar · arXiv)…</p>}

      {searched && !loading && papers.length === 0 && (
        <p style={{ color: 'var(--muted)' }}>No papers found. Try another term.</p>
      )}

      <div className="papers-list">
        {papers.map((p) => (
          <div className="paper-card" key={p.id}>
            <div style={{ flex: 1 }}>
              <h3>{p.title}</h3>
              {p.authors?.length > 0 && (
                <p style={{ color: 'var(--muted)', fontSize: 13, marginBottom: 6 }}>
                  {p.authors.join(', ')}
                  {p.year ? ` · ${p.year}` : ''}
                </p>
              )}
              <div style={{ marginTop: 8, fontSize: 12, color: 'var(--muted)' }}>
                {p.source} · {p.id}
                {p.doi ? ` · DOI: ${p.doi}` : ''}
              </div>
              <div className="links">
                {p.url && <a href={p.url} target="_blank" rel="noreferrer">View</a>}
                {p.pdfUrl && <a href={p.pdfUrl} target="_blank" rel="noreferrer">{p.pdfUrl.includes('arxiv') ? 'arXiv PDF' : 'Open PDF'}</a>}
                {p.doi && <a href={`https://doi.org/${p.doi}`} target="_blank" rel="noreferrer">DOI</a>}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
