import React from 'react'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import { render, screen, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { readFileSync } from 'fs'
import { fileURLToPath } from 'url'
import path from 'path'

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
  checkBackend: vi.fn(() => Promise.resolve({ connected: true })),
  register: vi.fn(),
  login: vi.fn(),
  logout: vi.fn(),
  me: vi.fn(),
  ApiError: class ApiError extends Error {},
}))

import App from '../App.jsx'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const rootDir = path.resolve(__dirname, '..', '..')

function setViewport(width, height = 800) {
  Object.defineProperty(window, 'innerWidth', { writable: true, configurable: true, value: width })
  Object.defineProperty(window, 'innerHeight', { writable: true, configurable: true, value: height })
}

function renderApp(path = '/') {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>
  )
}

describe('Mobile viewport & responsiveness', () => {
  beforeEach(() => {
    localStorage.clear()
  })

  it('index.html declares a responsive viewport meta tag', () => {
    const html = readFileSync(path.join(rootDir, 'index.html'), 'utf8')
    expect(html).toMatch(/<meta\s+name="viewport"/i)
    expect(html).toMatch(/width=device-width/i)
  })

  it('styles.css defines a mobile breakpoint for the feed/channel grids', () => {
    const css = readFileSync(path.join(rootDir, 'src', 'styles.css'), 'utf8')
    expect(css).toMatch(/@media\s*\(max-width:\s*760px\)/i)
    // Mobile grid rules collapse to 2 columns
    expect(css).toMatch(/max-width:\s*760px[\s\S]*?repeat\(2,\s*1fr\)/i)
  })

  it('renders the full app shell at a 375px mobile viewport', () => {
    setViewport(375, 667)
    const { container } = renderApp('/')
    // Top bar + bottom nav are present at mobile width
    expect(screen.getByText('Infonix')).toBeInTheDocument()
    expect(screen.getByText('Home')).toBeInTheDocument()
    expect(screen.getByText('Library')).toBeInTheDocument()
    // The app root element exists and is responsive
    expect(container.querySelector('.app')).toBeInTheDocument()
    expect(container.querySelector('.bottomnav')).toBeInTheDocument()
  })

  it('renders the Papers page at a 360px viewport without crashing', () => {
    setViewport(360, 640)
    const { container } = renderApp('/papers')
    const main = container.querySelector('.main')
    expect(within(main).getByText('Papers')).toBeInTheDocument()
    expect(screen.getByPlaceholderText(/Search papers/i)).toBeInTheDocument()
  })

  it('renders the Studio page with the prototype label at mobile width', () => {
    setViewport(390, 844)
    const { container } = renderApp('/studio')
    const main = container.querySelector('.main')
    // Match the h2 heading specifically (the prototype banner also mentions "Creator Studio")
    expect(within(main).getByRole('heading', { name: /Creator Studio/i })).toBeInTheDocument()
    // Fix #2: prototype label is present in the prototype banner
    const banner = container.querySelector('.prototype-banner')
    expect(banner).toBeInTheDocument()
    expect(banner.textContent).toMatch(/Prototype/i)
    expect(banner.textContent).toMatch(/metadata only/i)
  })
})
