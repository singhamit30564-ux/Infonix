import React, { useEffect, useState } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { getVideo, aiSummarize, aiAsk, aiFlashcards, getComments, addComment, toggleLike, toggleSave, getVideos, getUser } from '../api.js'
import { ErrorState } from '../components/State.jsx'

export default function Watch() {
  const { id } = useParams()
  const nav = useNavigate()
  const me = getUser()
  const [video, setVideo] = useState(null)
  const [loadError, setLoadError] = useState('')
  const [insights, setInsights] = useState(null)
  const [insightErr, setInsightErr] = useState('')
  const [cards, setCards] = useState(null)
  const [ask, setAsk] = useState('')
  const [answer, setAnswer] = useState(null)
  const [askErr, setAskErr] = useState('')
  const [comments, setComments] = useState([])
  const [comment, setComment] = useState('')
  const [liked, setLiked] = useState(false)
  const [saved, setSaved] = useState(false)
  const [likeCount, setLikeCount] = useState(0)
  const [related, setRelated] = useState([])
  const [actionErr, setActionErr] = useState('')
  const [videoLoading, setVideoLoading] = useState(true)
  const [videoErr, setVideoErr] = useState('')

  useEffect(() => {
    setVideo(null); setLoadError(''); setInsights(null); setCards(null)
    setVideoLoading(true); setVideoErr('')
    getVideo(id).then((v) => {
      setVideo(v)
      setLikeCount(v.likes || 0)
      if (v.title) aiSummarize({ title: v.title, description: v.description, tags: v.tags, video_id: v.id }).then(setInsights).catch((e) => setInsightErr(e.message))
      if (v.title) aiFlashcards({ title: v.title, tags: v.tags }).then(setCards).catch(() => {})
      getComments(id).then(setComments).catch(() => {})
    }).catch((err) => setLoadError(err.message || 'Failed to load video'))
    getVideos().then((all) => setRelated(all.filter((x) => x.id !== id).slice(0, 5))).catch(() => {})
  }, [id])

  if (loadError) return <ErrorState message={loadError} />
  if (!video) {
    return (
      <div>
        <div className="skel" style={{ aspectRatio: '16/9', borderRadius: 'var(--radius)' }} />
        <div className="skel skel-line w-80" style={{ height: 22, marginTop: 16 }} />
        <div className="skel skel-line w-40" style={{ marginTop: 8 }} />
        <div className="skel-card" style={{ marginTop: 18 }}><div className="skel skel-line w-80" /><div className="skel skel-line w-60" /></div>
      </div>
    )
  }

  const guard = (fn) => (e) => {
    setActionErr('')
    if (!me) { setActionErr('Please log in to do this.'); return }
    fn(e)
  }
  const onLike = guard(() => toggleLike('video', id).then((r) => { setLiked(r.liked); setLikeCount(r.likes) }).catch((err) => setActionErr(err.message)))
  const onSave = guard(() => toggleSave('video', id).then((r) => setSaved(r.saved)).catch((err) => setActionErr(err.message)))
  const onComment = guard((e) => { e.preventDefault(); if (!comment.trim()) return; addComment(id, comment).then((c) => { setComments([...comments, c]); setComment('') }).catch((err) => setActionErr(err.message)) })
  const onAsk = (e) => {
    e.preventDefault(); setAskErr('')
    if (!ask.trim()) return
    aiAsk({ question: ask, video_id: id }).then(setAnswer).catch((err) => setAskErr(err.message))
  }

  return (
    <div className="watch">
      <div className="watch-main">
        <div className="player" style={{ position: 'relative', background: '#000' }}>
          {video.tags && video.tags.includes('demo') && (
            <div style={{
              position: 'absolute', top: 12, left: 12, zIndex: 5,
              background: 'rgba(0,0,0,0.72)', color: '#fbbf24', fontSize: 11, fontWeight: 700,
              padding: '4px 10px', borderRadius: 999, letterSpacing: '0.04em',
              border: '1px solid rgba(251,191,36,0.4)',
            }}>DEMO CLIP — placeholder playback</div>
          )}
          {video.video_url ? (
            <>
              <video
                key={video.id}
                src={video.video_url}
                poster={video.thumb}
                controls
                playsInline
                preload="metadata"
                onLoadedData={() => { setVideoLoading(false); setVideoErr('') }}
                onError={() => { setVideoLoading(false); setVideoErr('The video source could not be loaded. Check your connection and try again.') }}
                style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'contain' }}
              />
              {videoLoading && (
                <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#fff' }}>
                  <div className="spinner" />
                </div>
              )}
              {videoErr && (
                <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 8, color: '#fca5a5', textAlign: 'center', padding: 16 }}>
                  <div style={{ fontSize: 28 }}>⚠️</div>
                  <div style={{ fontSize: 14 }}>{videoErr}</div>
                </div>
              )}
            </>
          ) : (
            <img src={video.thumb} alt={video.title} style={{ width: '100%', aspectRatio: '16/9', objectFit: 'cover' }} />
          )}
        </div>
        <h1 className="watch-title">{video.title}</h1>
        <div className="watch-meta">
          <Link to={`/channel/${encodeURIComponent(video.channel)}`} style={{ color: 'var(--text)', textDecoration: 'none' }}>{video.channel}</Link>
          <span>{video.views_str || video.views} views</span>
          <span className="mono">{video.duration}</span>
        </div>
        <div className="actions">
          <button className={`btn ${liked ? 'primary' : ''}`} onClick={onLike}>👍 {likeCount}</button>
          <button className={`btn ${saved ? 'primary' : ''}`} onClick={onSave}>{saved ? '⭐ Saved' : '⭐ Save'}</button>
          <button className="btn">📤 Share</button>
          <button className="btn">🔗 Copy link</button>
        </div>
        {actionErr && <div className="ai-note" style={{ color: '#fca5a5' }}>⚠️ {actionErr}</div>}

        <div className="watch-desc">{video.description}</div>

        {/* AI Insights — clearly-labelled DEMO (fix #1) */}
        <div className="ai-panel">
          <h3>✨ AI Insights <span className="free-badge">FREE</span> <span className="demo-label">🧪 DEMO</span></h3>
          {!insights && !insightErr ? (
            <>
              <div className="skel skel-line w-80" /><div className="skel skel-line w-60" /><div className="skel skel-line w-40" />
            </>
          ) : insightErr ? (
            <div className="ai-note" style={{ color: '#fca5a5' }}>⚠️ AI Insights unavailable: {insightErr}</div>
          ) : (
            <>
              <div className="tldr"><strong>TL;DR:</strong> {insights.tldr}</div>
              {insights.key_points?.length > 0 && (
                <ul className="ai-points">
                  {insights.key_points.map((p, i) => <li key={i}>📌 {p}</li>)}
                </ul>
              )}
              {insights.citations && insights.citations.length > 0 ? (
                <div style={{ marginTop: 12 }}>
                  <strong style={{ fontSize: 14 }}>📚 Citations:</strong>
                  {insights.citations.map((c, i) => <span className="cite mono" key={i} style={{ marginLeft: 10 }}>{c}</span>)}
                </div>
              ) : (
                <div style={{ marginTop: 12, fontSize: 13, color: 'var(--muted)' }}>
                  No citations — this demo does not fabricate timestamps or references.
                </div>
              )}
              {insights.note && <div className="ai-note">{insights.note}</div>}
            </>
          )}

          <form className="ai-qa" onSubmit={onAsk}>
            <input value={ask} onChange={(e) => setAsk(e.target.value)} placeholder="Ask Infonix anything about this video…" />
          </form>
          {askErr && <div className="ai-note" style={{ color: '#fca5a5' }}>⚠️ {askErr}</div>}
          {answer && (
            <div className="ai-answer">
              {answer.answer}
              <div style={{ marginTop: 6 }}>
                {answer.citations && answer.citations.length > 0
                  ? answer.citations.map((c, i) => <span className="cite mono" key={i} style={{ marginRight: 10 }}>{c}</span>)
                  : <span className="cite mono" style={{ color: 'var(--muted)' }}>no fabricated citations</span>}
              </div>
              {answer.note && <div className="ai-note">{answer.note}</div>}
            </div>
          )}

          {cards && (cards.flashcards?.length > 0 || cards.quiz?.length > 0) && (
            <div style={{ marginTop: 18 }}>
              <strong style={{ fontSize: 14 }}>🃏 Flashcards & Quiz</strong>
              <div className="flashcards">
                {cards.flashcards.map((f, i) => (
                  <div className="flashcard" key={i} onClick={(e) => e.currentTarget.classList.toggle('open')}>
                    <div className="fc-q">Q: {f.q}</div>
                    <div className="fc-a">A: {f.a}</div>
                  </div>
                ))}
              </div>
              {cards.quiz?.map((qz, i) => (
                <div className="quiz-item" key={i}>
                  <div className="qz-q">{qz.q}</div>
                  <div className="qz-a">→ {qz.a}</div>
                </div>
              ))}
              {cards.note && <div className="ai-note">{cards.note}</div>}
            </div>
          )}
        </div>

        {/* Comments */}
        <div className="comments">
          <h3>💬 Comments ({comments.length})</h3>
          <form className="comment-input" onSubmit={onComment}>
            <img src={`https://picsum.photos/seed/${me ? me.id : 'guest'}/38/38`} alt="you" />
            <input value={comment} onChange={(e) => setComment(e.target.value)} placeholder={me ? 'Add a comment…' : 'Log in to comment…'} />
          </form>
          {comments.map((c) => (
            <div className="comment" key={c.id}>
              <img src={`https://picsum.photos/seed/${c.user_id}/38/38`} alt="" />
              <div className="c-body">
                <div className="c-head">
                  <span className="c-name">{c.name}</span>
                  <span className="c-time">{c.created_at}</span>
                </div>
                <div className="c-text">{c.text}</div>
                <div className="c-actions">👍 · 👎 · Reply</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      <aside>
        <h3 style={{ marginBottom: 16, letterSpacing: '-0.02em' }}>Related</h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          {related.map((v) => (
            <div key={v.id} className="video-card" onClick={() => nav(`/watch/${v.id}`)}>
              <div className="thumb" style={{ height: 120, aspectRatio: '16/9' }}>
                <img src={v.thumb} alt={v.title} />
                <div className="badge mono">{v.duration}</div>
              </div>
              <div className="card-title" style={{ marginTop: 8 }}>{v.title}</div>
              <div className="card-channel">{v.channel} · {v.views_str || v.views} views</div>
            </div>
          ))}
        </div>
      </aside>
    </div>
  )
}
