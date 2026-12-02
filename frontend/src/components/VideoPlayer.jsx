import React, { useEffect, useRef, useState } from 'react'

// Extract a YouTube video id from any common YouTube URL form
// (youtube.com/watch?v=, youtu.be/, youtube.com/embed/, youtube.com/shorts/).
export function youtubeId(url) {
  if (!url) return null
  const patterns = [
    /(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/|youtube\.com\/shorts\/|youtube\.com\/live\/)([\w-]{11})/,
  ]
  for (const re of patterns) {
    const m = url.match(re)
    if (m) return m[1]
  }
  return null
}

// Detect whether a URL is a YouTube link we can embed.
export function isYouTube(url) {
  return !!youtubeId(url)
}

/**
 * Unified playback surface for the Infonix app.
 * - YouTube URLs render a responsive iframe embed.
 * - Any other URL (direct .mp4, /media/...) renders a native <video> element.
 * Shows a loading spinner and a clear error state when the source fails.
 */
export default function VideoPlayer({ url, poster, controls = true, autoPlay = false, className = '', style = {} }) {
  const yt = isYouTube(url)
  const id = yt ? youtubeId(url) : null
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const loadedRef = useRef(false)

  useEffect(() => {
    setLoading(true)
    setError('')
    loadedRef.current = false
  }, [url, id])

  if (yt) {
    return (
      <div style={{ position: 'absolute', inset: 0, background: '#000' }} className={className}>
        <iframe
          key={id}
          src={`https://www.youtube.com/embed/${id}?rel=0&modestbranding=1`}
          title="video player"
          allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
          allowFullScreen
          style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', border: 0 }}
          onLoad={() => { setLoading(false) }}
          onError={() => { setLoading(false); setError('The embedded video could not be loaded. Check your connection and try again.') }}
        />
        {loading && (
          <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div className="spinner" />
          </div>
        )}
        {error && (
          <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 8, color: '#fca5a5', textAlign: 'center', padding: 16 }}>
            <div style={{ fontSize: 28 }}>⚠️</div>
            <div style={{ fontSize: 14 }}>{error}</div>
          </div>
        )}
      </div>
    )
  }

  return (
    <div style={{ position: 'relative', background: '#000' }} className={className}>
      <video
        key={url}
        src={url}
        poster={poster}
        controls={controls}
        autoPlay={autoPlay}
        muted={autoPlay}
        playsInline
        preload="metadata"
        onLoadedData={() => { setLoading(false); setError('') }}
        onError={() => { setLoading(false); setError('The video source could not be loaded. Check your connection and try again.') }}
        style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'contain', ...style }}
      />
      {loading && (
        <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div className="spinner" />
        </div>
      )}
      {error && (
        <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 8, color: '#fca5a5', textAlign: 'center', padding: 16 }}>
          <div style={{ fontSize: 28 }}>⚠️</div>
          <div style={{ fontSize: 14 }}>{error}</div>
        </div>
      )}
    </div>
  )
}
