import React from 'react'

// Honest loading skeleton fallback for pages that don't have a dedicated one.
export function LoadingRows({ count = 4 }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="skel skel-line" style={{ height: 80 }} />
      ))}
    </div>
  )
}

// Clear, honest error state — used whenever the backend is unreachable or a
// request fails. We do NOT substitute fake data; we say what's wrong.
export function ErrorState({ message, onRetry }) {
  return (
    <div className="empty-state">
      <h3>⚠️ {message || 'Something went wrong'}</h3>
      <p>
        The Infonix backend could not be reached or returned an error. This is a
        real connection issue — no placeholder data is shown in its place.
      </p>
      {onRetry && (
        <button className="btn" onClick={onRetry} style={{ marginTop: 12 }}>Retry</button>
      )}
    </div>
  )
}

// Generic hook: run an async loader, expose loading/error/data.
export function useAsync(fn, deps = []) {
  const [state, setState] = React.useState({ loading: true, error: null, data: null })
  const [tick, setTick] = React.useState(0)
  React.useEffect(() => {
    let alive = true
    setState((s) => ({ ...s, loading: true, error: null }))
    fn().then((data) => { if (alive) setState({ loading: false, error: null, data }) })
      .catch((err) => { if (alive) setState({ loading: false, error: err.message || 'Request failed', data: null }) })
    return () => { alive = false }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick])
  return { ...state, retry: () => setTick((t) => t + 1) }
}
