import { useEffect, useState, useCallback } from 'react'
import { getRuns, getRun } from '../api'
import type { Suite, Run } from '../types'
import StatusBadge from '../components/StatusBadge'
import RunDetail from './RunDetail'
import NewRunModal from './NewRunModal'
import RegressionView from './RegressionView'

interface Props { suite: Suite }

type Tab = 'runs' | 'regression'

export default function SuiteView({ suite }: Props) {
  const [runs, setRuns] = useState<Run[]>([])
  const [selectedRun, setSelectedRun] = useState<Run | null>(null)
  const [showNewRun, setShowNewRun] = useState(false)
  const [polling, setPolling] = useState(false)
  const [tab, setTab] = useState<Tab>('runs')

  const fetchRuns = useCallback(() => {
    getRuns(suite.id).then(setRuns)
  }, [suite.id])

  useEffect(() => {
    fetchRuns()
    setSelectedRun(null)
    setTab('runs')
  }, [fetchRuns, suite.id])

  useEffect(() => {
    const active = runs.some(r => r.status === 'pending' || r.status === 'running')
    if (!active) { setPolling(false); return }
    setPolling(true)
    const id = setInterval(async () => {
      const updated = await Promise.all(runs.map(r => getRun(r.id)))
      setRuns(updated)
      if (selectedRun) {
        const fresh = updated.find(r => r.id === selectedRun.id)
        if (fresh) setSelectedRun(fresh)
      }
    }, 2000)
    return () => clearInterval(id)
  }, [runs, selectedRun])

  const tabStyle = (active: boolean): React.CSSProperties => ({
    padding: '8px 16px',
    fontSize: 13,
    fontWeight: active ? 700 : 400,
    color: active ? 'var(--bright)' : 'var(--muted)',
    borderBottom: active ? '2px solid var(--accent)' : '2px solid transparent',
    cursor: 'pointer',
    background: 'transparent',
    border: 'none',
    borderBottom: active ? '2px solid var(--accent)' : '2px solid transparent',
  })

  return (
    <div style={{ display: 'flex', flex: 1, minHeight: 0 }}>
      {/* Runs list */}
      <div style={{
        width: 320,
        borderRight: '1px solid var(--border)',
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden',
        flexShrink: 0,
      }}>
        <div style={{
          padding: '12px 16px',
          borderBottom: '1px solid var(--border)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}>
          <div>
            <div style={{ fontWeight: 700, color: 'var(--bright)' }}>{suite.name}</div>
            <div style={{ fontSize: 11, color: 'var(--muted)' }}>
              {runs.length} run{runs.length !== 1 ? 's' : ''}
              {polling && <span style={{ color: 'var(--cyan)', marginLeft: 8 }}>● live</span>}
            </div>
          </div>
          <button onClick={() => setShowNewRun(true)} style={{
            background: 'var(--accent)', color: '#fff',
            border: 'none', borderRadius: 6,
            padding: '6px 12px', cursor: 'pointer',
            fontSize: 12, fontWeight: 600,
          }}>+ Run</button>
        </div>

        <div style={{ overflowY: 'auto', flex: 1 }}>
          {runs.length === 0 && (
            <div style={{ padding: 16, color: 'var(--muted)', fontSize: 13 }}>
              No runs yet. Click + Run to start one.
            </div>
          )}
          {runs.map(run => (
            <div
              key={run.id}
              onClick={() => { setSelectedRun(run); setTab('runs') }}
              style={{
                padding: '12px 16px',
                cursor: 'pointer',
                borderBottom: '1px solid var(--border)',
                background: selectedRun?.id === run.id && tab === 'runs' ? 'var(--surface2)' : 'transparent',
                borderLeft: selectedRun?.id === run.id && tab === 'runs' ? '3px solid var(--accent)' : '3px solid transparent',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div style={{ fontWeight: 600, color: 'var(--bright)', fontSize: 13 }}>
                  {run.model_name}
                  {run.model_version && (
                    <span style={{ color: 'var(--muted)', marginLeft: 6, fontSize: 11 }}>{run.model_version}</span>
                  )}
                </div>
                <StatusBadge status={run.status} />
              </div>
              <div style={{ display: 'flex', gap: 12, marginTop: 4, fontSize: 12, color: 'var(--muted)' }}>
                {run.pass_rate !== null && (
                  <span style={{ color: run.pass_rate >= 0.8 ? 'var(--green)' : 'var(--yellow)' }}>
                    {Math.round(run.pass_rate * 100)}% pass
                  </span>
                )}
                {run.total_cases !== null && (
                  <span>{run.passed_cases}/{run.total_cases} passed</span>
                )}
              </div>
              <div style={{ fontSize: 11, color: 'var(--muted)', marginTop: 2 }}>
                {new Date(run.created_at).toLocaleString()}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Detail panel */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        {/* Tabs */}
        <div style={{
          display: 'flex',
          borderBottom: '1px solid var(--border)',
          background: 'var(--surface)',
          flexShrink: 0,
        }}>
          <button style={tabStyle(tab === 'runs')} onClick={() => setTab('runs')}>
            Run Detail
          </button>
          <button style={tabStyle(tab === 'regression')} onClick={() => setTab('regression')}>
            Regression ↗
          </button>
        </div>

        <div style={{ flex: 1, overflow: 'auto' }}>
          {tab === 'runs' && (
            selectedRun
              ? <RunDetail run={selectedRun} />
              : <div style={{ padding: 32, color: 'var(--muted)', fontSize: 13 }}>Select a run to view details</div>
          )}
          {tab === 'regression' && (
            <RegressionView suiteId={suite.id} runs={runs} />
          )}
        </div>
      </div>

      {showNewRun && (
        <NewRunModal
          suite={suite}
          onClose={() => setShowNewRun(false)}
          onCreated={() => { fetchRuns(); setShowNewRun(false) }}
        />
      )}
    </div>
  )
}
