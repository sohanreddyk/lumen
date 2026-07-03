import { useEffect, useState } from 'react'
import { getSuites } from '../api'
import type { Suite } from '../types'

interface Props {
  onSelect: (suite: Suite) => void
  selected: Suite | null
}

export default function SuiteList({ onSelect, selected }: Props) {
  const [suites, setSuites] = useState<Suite[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getSuites().then(s => { setSuites(s); setLoading(false) })
  }, [])

  if (loading) return <div style={{ padding: 16, color: 'var(--muted)' }}>Loading suites…</div>
  if (!suites.length) return (
    <div style={{ padding: 16, color: 'var(--muted)' }}>
      No suites yet. Create one via the API.
    </div>
  )

  return (
    <div>
      {suites.map(s => (
        <div
          key={s.id}
          onClick={() => onSelect(s)}
          style={{
            padding: '12px 16px',
            cursor: 'pointer',
            borderBottom: '1px solid var(--border)',
            background: selected?.id === s.id ? 'var(--surface2)' : 'transparent',
            borderLeft: selected?.id === s.id ? '3px solid var(--accent)' : '3px solid transparent',
          }}
        >
          <div style={{ fontWeight: 600, color: 'var(--bright)' }}>{s.name}</div>
          {s.description && (
            <div style={{ fontSize: 12, color: 'var(--muted)', marginTop: 2 }}>{s.description}</div>
          )}
        </div>
      ))}
    </div>
  )
}
