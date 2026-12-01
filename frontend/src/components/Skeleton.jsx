import React from 'react'

// Reusable skeleton loaders for a premium loading feel
export function FeedSkeleton({ count = 6 }) {
  return (
    <div className="feed">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i}>
          <div className="skel skel-thumb" />
          <div className="card-meta" style={{ marginTop: 12 }}>
            <div className="skel skel-line w-80" />
            <div className="skel skel-line w-40" />
            <div className="skel skel-line w-60" style={{ height: 12 }} />
          </div>
        </div>
      ))}
    </div>
  )
}

export function ChannelSkeleton({ count = 6 }) {
  return (
    <div className="channel-grid">
      {Array.from({ length: count }).map((_, i) => (
        <div className="skel-card" key={i} style={{ textAlign: 'center' }}>
          <div className="skel skel-avatar" style={{ margin: '0 auto 10px' }} />
          <div className="skel skel-line w-60" style={{ margin: '0 auto' }} />
          <div className="skel skel-line w-40" style={{ margin: '8px auto 0', height: 12 }} />
        </div>
      ))}
    </div>
  )
}

export function SparkSkeleton({ count = 3 }) {
  return (
    <div className="spark-column">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="spark-card" style={{ display: 'block' }}>
          <div className="skel" style={{ width: '100%', aspectRatio: '9/16', borderRadius: 'var(--radius)' }} />
        </div>
      ))}
    </div>
  )
}

export function PaperSkeleton({ count = 4 }) {
  return (
    <div className="papers-list">
      {Array.from({ length: count }).map((_, i) => (
        <div className="skel-card" key={i}>
          <div className="skel skel-line w-80" />
          <div className="skel skel-line w-60" style={{ height: 12 }} />
          <div className="skel skel-line w-40" style={{ height: 12 }} />
        </div>
      ))}
    </div>
  )
}

export function LineSkeleton({ w = 'w-80' }) {
  return <div className={`skel skel-line ${w}`} />
}
