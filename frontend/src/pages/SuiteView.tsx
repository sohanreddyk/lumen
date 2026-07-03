import { useEffect, useState, useCallback } from 'react'
import { getRuns, getRun } from '../api'
import type { Suite, Run } from '../types'
import StatusBadge from '../components/StatusBadge'
import ScoreRing from '../components/ScoreRing'
import RunDetail from './RunDetail'
import NewRunModal from './NewRunModal'

interface Props { suite: Suite }

export default function SuiteView({ suite }: Props) {
  const [runs, setRuns] = useState<Run[]>([])
  const [selectedRun, setSelectedRun] = useState<Run | null>(null)
  const [showNewRun, setShowNewRun] = useState(false)
  const [polling, setPolling] = useState(false)

  const fetchRuns = useCallback(() => {
    getRuns(suite.id).then(setRuns)
  }, [suite.id])

  useEffect(() => {
    fetchRuns()
  }, [fetchRuns])

  // Poll every 2s if any run is pending/running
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

  return (
    <div style={{ display: 'flex', flex: 1, minHeight: 0 }}>
      {/* Runs list */}
      <div style={{
        width: 340,
        borderRight: '1px solid var(--border)',
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden',
      }}>
        <div style={{
          padding: '14px 16px',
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
            background: 'var(--accent)',
            color: '#fff',
            border: 'none',
            borderRadius: 6,
            padding: '6px 12px',
            cursor: 'pointer',
            fontSize: 12,
            fontWeight: 600,
          }}>
            + Run
          </button>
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
              onClick={() => setSelectedRun(run)}
              style={{
                padding: '12px 16px',
                cursor: 'pointer',
                borderBottom: '1px solid var(--border)',
                background: selectedRun?.id === run.id ? 'var(--surface2)' : 'transparent',
                borderLeft: selectedRun?.id === run.id ? '3px solid var(--accent)' : '3px solid transparent',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div style={{ fontWeight: 600, color: 'var(--bright)', fontSize: 13 }}>
                  {run.model_name}
                  {run.model_version && (
                    <span style={{ color: 'var(--muted)', marginLeft: 6, fontSize: 11 }}>
                      {run.model_version}
                    </span>
                  )}
                </div>
                <StatusBadge status={run.status} />
              </div>
              <div style={{ display: 'flex', gap: 16, marginTop: 6, fontSize: 12, color: 'var(--muted)' }}>
                {run.pass_rate !== null && (
                  <span style={{ color: run.pass_rate >= 0.8 ? 'var(--green)' : 'var(--yellow)' }}>
                    {Math.round(run.pass_rate * 100)}% pass
                  </span>
                )}
                {run.avg_score !== null && (
                  <span>avg {run.avg_score.toFixed(2)}</span>
                )}
                {run.total_cases !== null && (
                  <span>{run.passed_cases}/{run.total_cases} passed</span>
                )}
              </div>
              <div style={{ fontSize: 11, color: 'var(--muted)', marginTop: 4 }}>
                {new Date(run.created_at).toLocaleString()}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Run detail */}
      <div style={{ flex: 1, overflow: 'auto' }}>
        {selectedRun
          ? <RunDetail run={selectedRun} />
          : (
            <div style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              height: '100%',
              color: 'var(--muted)',
              fontSize: 14,
            }}>
              Select a run to view details
            </div>
          )
        }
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
