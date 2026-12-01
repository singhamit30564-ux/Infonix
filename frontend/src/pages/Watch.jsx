import React, { useEffect, useState } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { getVideo, aiSummarize, aiAsk, aiFlashcards, getComments, addComment, toggleLike, toggleSave, getVideos, USER_ID } from '../api.js'

export default function Watch() {
  const { id } = useParams()
  const nav = useNavigate()
  const [video, setVideo] = useState(null)
  const [insights, setInsights] = useState(null)
  const [cards, setCards] = useState(null)
  const [ask, setAsk] = useState('')
  const [answer, setAnswer] = useState(null)
  const [comments, setComments] = useState([])
  const [comment, setComment] = useState('')
  const [liked, setLiked] = useState(false)
  const [saved, setSaved] = useState(false)
  const [likeCount, setLikeCount] = useState(0)
  const [related, setRelated] = useState([])

  useEffect(() => {
    setVideo(null); setInsights(null); setCards(null)
    getVideo(id).then((v) => {
      setVideo(v)
      setLikeCount(v.likes || 0)
      if (v.title) aiSummarize({ title: v.title, description: v.description, tags: v.tags, video_id: v.id }).then(setInsights)
      if (v.title) aiFlashcards({ title: v.title, tags: v.tags }).then(setCards)
      getComments(id).then(setComments)
    })
    getVideos().then((all) => setRelated(all.filter((x) => x.id !== id).slice(0, 5)))
  }, [id])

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

  const onLike = () => toggleLike('video', id).then((r) => { setLiked(r.liked); setLikeCount(r.likes); })
  const onSave = () => toggleSave('video', id).then((r) => setSaved(r.saved))
  const onComment = (e) => { e.preventDefault(); if (!comment.trim()) return; addComment(id, comment).then((c) => { setComments([...comments, c]); setComment('') }) }
  const onAsk = (e) => { e.preventDefault(); if (!ask.trim()) return; aiAsk({ question: ask, video_id: id }).then(setAnswer) }

  return (
    <div className="watch">
      <div className="watch-main">
        <div className="player" onClick={() => nav('/')}>
          <img src={video.thumb} alt={video.title} />
          <div className="play-icon">▶</div>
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

        <div className="watch-desc">{video.description}</div>

        {/* AI Insights */}
        <div className="ai-panel">
          <h3>✨ AI Insights <span className="free-badge">FREE</span></h3>
          {!insights ? (
            <>
              <div className="skel skel-line w-80" /><div className="skel skel-line w-60" /><div className="skel skel-line w-40" />
            </>
          ) : (
            <>
              <div className="tldr"><strong>TL;DR:</strong> {insights.tldr}</div>
              {insights.key_points?.length > 0 && (
                <ul className="ai-points">
                  {insights.key_points.map((p, i) => <li key={i}>📌 {p}</li>)}
                </ul>
              )}
              <div style={{ marginTop: 12 }}>
                <strong style={{ fontSize: 14 }}>📚 Citations:</strong>
                {insights.citations?.map((c, i) => <span className="cite mono" key={i} style={{ marginLeft: 10 }}>{c}</span>)}
              </div>
            </>
          )}

          <form className="ai-qa" onSubmit={onAsk}>
            <input value={ask} onChange={(e) => setAsk(e.target.value)} placeholder="Ask Infonix anything about this video…" />
          </form>
          {answer && (
            <div className="ai-answer">
              {answer.answer}
              <div style={{ marginTop: 6 }}>
                {answer.citations?.map((c, i) => <span className="cite mono" key={i} style={{ marginRight: 10 }}>{c}</span>)}
              </div>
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
            </div>
          )}
        </div>

        {/* Comments */}
        <div className="comments">
          <h3>💬 Comments ({comments.length})</h3>
          <form className="comment-input" onSubmit={onComment}>
            <img src={`https://picsum.photos/seed/${USER_ID}/38/38`} alt="you" />
            <input value={comment} onChange={(e) => setComment(e.target.value)} placeholder="Add a comment…" />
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
