import { useState, useEffect } from 'react'
import axios from 'axios'
import SuiteList from './components/SuiteList'
import SuiteView from './pages/SuiteView'
import AlertsPanel from './pages/AlertsPanel'
import type { Suite } from './types'
import './index.css'

type View = 'suites' | 'alerts'

export default function App() {
  const [selectedSuite, setSelectedSuite] = useState<Suite | null>(null)
  const [view, setView] = useState<View>('suites')
  const [unackedAlerts, setUnackedAlerts] = useState(0)

  useEffect(() => {
    const fetch = () => {
      axios.get('/api/alerts/count').then(r => setUnackedAlerts(r.data.unacknowledged))
    }
    fetch()
    const id = setInterval(fetch, 10000)
    return () => clearInterval(id)
  }, [])

  const navBtn = (label: string, v: View, badge?: number): React.ReactNode => (
    <button
      onClick={() => setView(v)}
      style={{
        background: 'transparent',
        border: 'none',
        borderBottom: view === v ? '2px solid var(--accent)' : '2px solid transparent',
        color: view === v ? 'var(--bright)' : 'var(--muted)',
        padding: '0 4px',
        height: '100%',
        cursor: 'pointer',
        fontSize: 13,
        fontWeight: view === v ? 700 : 400,
        display: 'flex',
        alignItems: 'center',
        gap: 6,
      }}
    >
      {label}
      {badge ? (
        <span style={{
          background: '#f87171', color: '#fff',
          borderRadius: 99, padding: '1px 6px',
          fontSize: 10, fontWeight: 700,
        }}>{badge}</span>
      ) : null}
    </button>
  )

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
      <nav style={{
        height: 52,
        background: 'var(--surface)',
        borderBottom: '1px solid var(--border)',
        display: 'flex',
        alignItems: 'center',
        padding: '0 20px',
        gap: 20,
        flexShrink: 0,
      }}>
        <span style={{ fontWeight: 800, fontSize: 16, color: 'var(--bright)', letterSpacing: '-0.02em' }}>
          ☀ Lumen
        </span>
        <span style={{
          fontSize: 11, fontWeight: 600, color: 'var(--accent)',
          background: 'rgba(99,102,241,0.15)',
          padding: '2px 8px', borderRadius: 99,
          textTransform: 'uppercase', letterSpacing: '0.05em',
        }}>
          AI Eval Platform
        </span>
        <div style={{ flex: 1 }} />
        {navBtn('Suites', 'suites')}
        {navBtn('Alerts', 'alerts', unackedAlerts || undefined)}
        <a
          href="http://localhost:8000/docs"
          target="_blank"
          rel="noreferrer"
          style={{ fontSize: 12, color: 'var(--muted)' }}
        >
          API Docs ↗
        </a>
      </nav>

      <div style={{ display: 'flex', flex: 1, minHeight: 0 }}>
        {view === 'suites' && (
          <>
            <div style={{
              width: 220,
              background: 'var(--surface)',
              borderRight: '1px solid var(--border)',
              display: 'flex',
              flexDirection: 'column',
              flexShrink: 0,
            }}>
              <div style={{
                padding: '12px 16px',
                borderBottom: '1px solid var(--border)',
                fontSize: 11,
                fontWeight: 700,
                color: 'var(--muted)',
                textTransform: 'uppercase',
                letterSpacing: '0.08em',
              }}>
                Eval Suites
              </div>
              <SuiteList onSelect={setSelectedSuite} selected={selectedSuite} />
            </div>

            <div style={{ flex: 1, display: 'flex', flexDirection: 'column', minWidth: 0 }}>
              {selectedSuite
                ? <SuiteView suite={selectedSuite} />
                : (
                  <div style={{
                    flex: 1,
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'var(--muted)',
                    gap: 8,
                  }}>
                    <div style={{ fontSize: 32 }}>☀</div>
                    <div style={{ fontWeight: 600, color: 'var(--text)' }}>Lumen</div>
                    <div style={{ fontSize: 13 }}>Select an eval suite from the sidebar</div>
                  </div>
                )
              }
            </div>
          </>
        )}

        {view === 'alerts' && (
          <div style={{ flex: 1, overflow: 'auto' }}>
            <AlertsPanel />
          </div>
        )}
      </div>
    </div>
  )
}
