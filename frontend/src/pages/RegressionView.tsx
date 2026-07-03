import { useState } from 'react'
import type { Run } from '../types'
import axios from 'axios'

interface CaseRegression {
  test_case_id: string
  score_a: number
  score_b: number
  delta: number
  regressed: boolean
  passed_a: boolean
  passed_b: boolean
}

interface RegressionReport {
  run_a_id: string
  run_b_id: string
  model_a: string
  model_b: string
  mean_score_a: number
  mean_score_b: number
  score_delta: number
  pass_rate_a: number
  pass_rate_b: number
  pass_rate_delta: number
  regressed: boolean
  regression_threshold: number
  p_value: number | null
  effect_size: number | null
  statistically_significant: boolean | null
  case_regressions: CaseRegression[]
  regressed_cases: number
  improved_cases: number
  unchanged_cases: number
}

interface Props {
  suiteId: string
  runs: Run[]
}

export default function RegressionView({ suiteId, runs }: Props) {
  const completedRuns = runs.filter(r => r.status === 'completed')
  const [runA, setRunA] = useState(completedRuns[0]?.id ?? '')
  const [runB, setRunB] = useState(completedRuns[1]?.id ?? '')
  const [report, setReport] = useState<RegressionReport | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const compare = async () => {
    if (!runA || !runB || runA === runB) {
      setError('Select two different completed runs')
      return
    }
    setLoading(true)
    setError('')
    try {
      const res = await axios.get(
        `/api/suites/${suiteId}/regression?run_a=${runA}&run_b=${runB}`
      )
      setReport(res.data)
    } catch (e: unknown) {
      setError('Failed to compute regression report')
    } finally {
      setLoading(false)
    }
  }

  const selectStyle: React.CSSProperties = {
    background: 'var(--surface)',
    border: '1px solid var(--border)',
    borderRadius: 6,
    padding: '7px 10px',
    color: 'var(--bright)',
    fontSize: 13,
    flex: 1,
  }

  if (completedRuns.length < 2) {
    return (
      <div style={{ padding: 24, color: 'var(--muted)', fontSize: 13 }}>
        You need at least 2 completed runs to compare. Trigger another run with a different model or version.
      </div>
    )
  }

  return (
    <div style={{ padding: 24 }}>
      <div style={{ marginBottom: 20 }}>
        <div style={{ fontSize: 11, color: 'var(--muted)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: 12 }}>
          Compare runs
        </div>
        <div style={{ display: 'flex', gap: 10, alignItems: 'center', flexWrap: 'wrap' }}>
          <select style={selectStyle} value={runA} onChange={e => setRunA(e.target.value)}>
            {completedRuns.map(r => (
              <option key={r.id} value={r.id}>
                Baseline: {r.model_name} {r.model_version ?? ''} — {new Date(r.created_at).toLocaleString()}
              </option>
            ))}
          </select>
          <span style={{ color: 'var(--muted)' }}>vs</span>
          <select style={selectStyle} value={runB} onChange={e => setRunB(e.target.value)}>
            {completedRuns.map(r => (
              <option key={r.id} value={r.id}>
                New: {r.model_name} {r.model_version ?? ''} — {new Date(r.created_at).toLocaleString()}
              </option>
            ))}
          </select>
          <button onClick={compare} disabled={loading} style={{
            background: 'var(--accent)', border: 'none', borderRadius: 6,
            padding: '8px 18px', color: '#fff', cursor: 'pointer',
            fontSize: 13, fontWeight: 600, whiteSpace: 'nowrap',
            opacity: loading ? 0.6 : 1,
          }}>
            {loading ? 'Comparing…' : 'Compare →'}
          </button>
        </div>
        {error && <div style={{ color: 'var(--red)', fontSize: 12, marginTop: 8 }}>{error}</div>}
      </div>

      {report && (
        <div>
          {/* Summary banner */}
          <div style={{
            background: report.regressed ? 'rgba(248,113,113,0.1)' : 'rgba(52,211,153,0.1)',
            border: `1px solid ${report.regressed ? '#f8717144' : '#34d39944'}`,
            borderRadius: 10,
            padding: '16px 20px',
            marginBottom: 20,
            display: 'flex',
            alignItems: 'center',
            gap: 16,
            flexWrap: 'wrap',
          }}>
            <div style={{ fontSize: 20 }}>{report.regressed ? '⚠' : '✓'}</div>
            <div style={{ flex: 1 }}>
              <div style={{
                fontWeight: 700,
                color: report.regressed ? 'var(--red)' : 'var(--green)',
                marginBottom: 4,
              }}>
                {report.regressed ? 'Regression detected' : 'No regression detected'}
              </div>
              <div style={{ fontSize: 13, color: 'var(--text)' }}>
                {report.model_a} → {report.model_b} ·
                Score: {report.mean_score_a.toFixed(3)} → {report.mean_score_b.toFixed(3)} (
                <span style={{ color: report.score_delta < 0 ? 'var(--red)' : 'var(--green)' }}>
                  {report.score_delta >= 0 ? '+' : ''}{report.score_delta.toFixed(3)}
                </span>)
              </div>
            </div>
            <div style={{ display: 'flex', gap: 20, fontSize: 13 }}>
              <div style={{ textAlign: 'center' }}>
                <div style={{ color: 'var(--red)', fontWeight: 700 }}>{report.regressed_cases}</div>
                <div style={{ color: 'var(--muted)', fontSize: 11 }}>regressed</div>
              </div>
              <div style={{ textAlign: 'center' }}>
                <div style={{ color: 'var(--green)', fontWeight: 700 }}>{report.improved_cases}</div>
                <div style={{ color: 'var(--muted)', fontSize: 11 }}>improved</div>
              </div>
              <div style={{ textAlign: 'center' }}>
                <div style={{ color: 'var(--muted)', fontWeight: 700 }}>{report.unchanged_cases}</div>
                <div style={{ color: 'var(--muted)', fontSize: 11 }}>unchanged</div>
              </div>
            </div>
          </div>

          {/* Statistical test result */}
          {report.p_value !== null && (
            <div style={{
              background: 'var(--surface)',
              border: '1px solid var(--border)',
              borderRadius: 10,
              padding: '14px 20px',
              marginBottom: 20,
              fontSize: 13,
              display: 'flex',
              gap: 32,
            }}>
              <div>
                <span style={{ color: 'var(--muted)' }}>Mann-Whitney U p-value: </span>
                <b style={{ color: 'var(--bright)' }}>{report.p_value.toFixed(4)}</b>
              </div>
              <div>
                <span style={{ color: 'var(--muted)' }}>Effect size: </span>
                <b style={{ color: 'var(--bright)' }}>{report.effect_size?.toFixed(4)}</b>
              </div>
              <div>
                <span style={{ color: 'var(--muted)' }}>Statistically significant: </span>
                <b style={{ color: report.statistically_significant ? 'var(--red)' : 'var(--green)' }}>
                  {report.statistically_significant ? 'Yes' : 'No'}
                </b>
              </div>
            </div>
          )}

          {/* Per-case breakdown */}
          <div style={{
            background: 'var(--surface)',
            border: '1px solid var(--border)',
            borderRadius: 10,
            overflow: 'hidden',
          }}>
            <div style={{ padding: '12px 16px', borderBottom: '1px solid var(--border)', fontSize: 12, color: 'var(--muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              Per-case breakdown
            </div>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
              <thead>
                <tr style={{ background: 'var(--surface2)' }}>
                  {['Test case', 'Score A', 'Score B', 'Delta', 'Passed A', 'Passed B', 'Status'].map(h => (
                    <th key={h} style={{ padding: '8px 12px', textAlign: 'left', color: 'var(--muted)', fontWeight: 600 }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {report.case_regressions.map((c, i) => (
                  <tr key={i} style={{
                    borderTop: '1px solid var(--border)',
                    background: c.regressed ? 'rgba(248,113,113,0.05)' : 'transparent',
                  }}>
                    <td style={{ padding: '8px 12px', color: 'var(--muted)', fontFamily: 'monospace', fontSize: 11 }}>
                      {c.test_case_id.slice(0, 12)}…
                    </td>
                    <td style={{ padding: '8px 12px' }}>{c.score_a.toFixed(3)}</td>
                    <td style={{ padding: '8px 12px' }}>{c.score_b.toFixed(3)}</td>
                    <td style={{ padding: '8px 12px', fontWeight: 700, color: c.delta < -0.01 ? 'var(--red)' : c.delta > 0.01 ? 'var(--green)' : 'var(--muted)' }}>
                      {c.delta >= 0 ? '+' : ''}{c.delta.toFixed(3)}
                    </td>
                    <td style={{ padding: '8px 12px', color: c.passed_a ? 'var(--green)' : 'var(--red)' }}>{c.passed_a ? '✓' : '✗'}</td>
                    <td style={{ padding: '8px 12px', color: c.passed_b ? 'var(--green)' : 'var(--red)' }}>{c.passed_b ? '✓' : '✗'}</td>
                    <td style={{ padding: '8px 12px' }}>
                      {c.regressed
                        ? <span style={{ color: 'var(--red)', fontWeight: 600 }}>⬇ regressed</span>
                        : c.delta > 0.01
                        ? <span style={{ color: 'var(--green)', fontWeight: 600 }}>⬆ improved</span>
                        : <span style={{ color: 'var(--muted)' }}>– unchanged</span>
                      }
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
