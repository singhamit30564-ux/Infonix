import React, { useState } from 'react'
import { searchPapers } from '../api.js'
import { PaperSkeleton } from '../components/Skeleton.jsx'

const TRENDING = ['transformer', 'RLHF', 'quantum computing', 'graph neural networks', 'diffusion models', 'protein folding', 'climate modeling', 'large language models']

export default function Papers() {
  const [q, setQ] = useState('')
  const [papers, setPapers] = useState([])
  const [loading, setLoading] = useState(false)
  const [searched, setSearched] = useState(false)

  const onSearch = (e, term) => {
    e.preventDefault()
    const query = (term ?? q).trim()
    if (!query) return
    setQ(query)
    setLoading(true)
    setSearched(true)
    searchPapers(query).then((data) => {
      setPapers((data.papers || []).map((p) => ({ ...p, authors: Array.isArray(p.authors) ? p.authors : [] })))
      setLoading(false)
    }).catch(() => { setPapers([]); setLoading(false) })
  }

  return (
    <div>
      <div className="section-head">
        <div>
          <h2>Papers</h2>
          <div className="sub">OpenAlex · Semantic Scholar · arXiv · Unpaywall</div>
        </div>
      </div>

      <form className="search-bar-wrap" onSubmit={(e) => onSearch(e)}>
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search papers — e.g. transformer, RLHF, quantum…" autoFocus />
        <button type="submit" disabled={loading}>{loading ? 'Searching…' : 'Search'}</button>
      </form>

      {loading ? <PaperSkeleton count={4} /> : (
        <>
          {!searched && (
            <div className="empty-state">
              <h3>Search open-access research</h3>
              <p>Free, deduped results from three sources — PDFs enriched via Unpaywall.</p>
              <div className="chips">
                {TRENDING.map((t) => (
                  <span className="chip" key={t} onClick={(e) => onSearch(e, t)}>🔥 {t}</span>
                ))}
              </div>
            </div>
          )}

          {searched && papers.length === 0 && (
            <div className="empty-state">
              <h3>No papers found</h3>
              <p>Try a trending topic or a different keyword.</p>
              <div className="chips">
                {TRENDING.slice(0, 5).map((t) => (
                  <span className="chip" key={t} onClick={(e) => onSearch(e, t)}>🔥 {t}</span>
                ))}
              </div>
            </div>
          )}

          {searched && papers.length > 0 && (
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
                    <div className="meta">
                      {p.source} · <span className="mono">{p.id}</span>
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
          )}
        </>
      )}
    </div>
  )
}
