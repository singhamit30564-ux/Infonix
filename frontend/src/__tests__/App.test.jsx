import React from 'react'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import { render, screen, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'

// Mock the API layer so tests don't hit the network.
vi.mock('../api.js', () => ({
  getVideos: vi.fn(() => Promise.resolve([])),
  getVideo: vi.fn(() => Promise.resolve(null)),
  getSparks: vi.fn(() => Promise.resolve([])),
  getChannels: vi.fn(() => Promise.resolve([])),
  getChannel: vi.fn(() => Promise.resolve(null)),
  getDirectory: vi.fn(() => Promise.resolve({ total: 0, categories: [] })),
  getComments: vi.fn(() => Promise.resolve([])),
  getLibrary: vi.fn(() => Promise.resolve({ saved: [], subscriptions: [] })),
  getUser: vi.fn(() => null),
  setAuth: vi.fn(),
  clearAuth: vi.fn(),
  checkBackend: vi.fn(() => Promise.resolve({ connected: false })),
  register: vi.fn(),
  login: vi.fn(),
  logout: vi.fn(),
  me: vi.fn(),
  ApiError: class ApiError extends Error {},
}))

import App from '../App.jsx'

function renderApp(path = '/') {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>
  )
}

describe('App shell', () => {
  beforeEach(() => {
    localStorage.clear()
  })

  it('renders the logo, top bar, and bottom navigation', () => {
    renderApp('/')
    expect(screen.getByText('Infonix')).toBeInTheDocument()
    // Bottom nav tabs
    expect(screen.getByText('Home')).toBeInTheDocument()
    expect(screen.getByText('Sparks')).toBeInTheDocument()
    expect(screen.getByText('Papers')).toBeInTheDocument()
    expect(screen.getByText('Channels')).toBeInTheDocument()
    expect(screen.getByText('Library')).toBeInTheDocument()
  })

  it('shows the backend-unreachable banner when the backend is offline', async () => {
    renderApp('/')
    // checkBackend resolves { connected: false }
    expect(await screen.findByText(/backend is not reachable/i)).toBeInTheDocument()
  })

  it('renders the Papers page with trending chips', () => {
    const { container } = renderApp('/papers')
    const main = container.querySelector('.main')
    expect(within(main).getByText('Papers')).toBeInTheDocument()
    expect(screen.getByText(/Search open-access research/i)).toBeInTheDocument()
  })
})
