import { useEffect, useState } from 'react'
import { getResults } from '../api'
import type { Run, Result } from '../types'
import StatusBadge from '../components/StatusBadge'
import ScoreRing from '../components/ScoreRing'
import {
  LineChart, Line, XAxis, YAxis, Tooltip,
  CartesianGrid, ResponsiveContainer, ReferenceLine,
} from 'recharts'

interface Props { run: Run }

export default function RunDetail({ run }: Props) {
  const [results, setResults] = useState<Result[]>([])

  useEffect(() => {
    if (run.status === 'completed' || run.status === 'failed') {
      getResults(run.id).then(setResults)
    }
  }, [run.id, run.status])

  const chartData = results.map((r, i) => ({
    name: `TC ${i + 1}`,
    score: parseFloat(r.score.toFixed(3)),
    latency: r.latency_ms,
  }))

  return (
    <div style={{ padding: 24 }}>
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'flex-start', gap: 20, marginBottom: 24 }}>
        {run.pass_rate !== null && (
          <ScoreRing value={run.pass_rate} size={72} />
        )}
        <div style={{ flex: 1 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6 }}>
            <h2 style={{ color: 'var(--bright)', fontWeight: 800, fontSize: 18 }}>
              {run.model_name}
            </h2>
            <StatusBadge status={run.status} />
          </div>
          <div style={{ display: 'flex', gap: 24, fontSize: 13, color: 'var(--muted)' }}>
            <span>Provider: <b style={{ color: 'var(--text)' }}>{run.provider}</b></span>
            <span>Evaluator: <b style={{ color: 'var(--text)' }}>
              {(run.config as Record<string,unknown>)?.evaluator as string ?? '—'}
            </b></span>
            {run.total_cases !== null && (
              <span>Cases: <b style={{ color: 'var(--text)' }}>{run.passed_cases}/{run.total_cases}</b></span>
            )}
            {run.avg_score !== null && (
              <span>Avg score: <b style={{ color: 'var(--text)' }}>{run.avg_score.toFixed(3)}</b></span>
            )}
          </div>
          {run.error_message && (
            <div style={{ marginTop: 8, color: 'var(--red)', fontSize: 12 }}>
              ⚠ {run.error_message}
            </div>
          )}
        </div>
      </div>

      {/* Score chart */}
      {chartData.length > 0 && (
        <div style={{
          background: 'var(--surface)',
          border: '1px solid var(--border)',
          borderRadius: 10,
          padding: 20,
          marginBottom: 24,
        }}>
          <div style={{ fontSize: 12, color: 'var(--muted)', marginBottom: 12, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            Score per test case
          </div>
          <ResponsiveContainer width="100%" height={160}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e2235" />
              <XAxis dataKey="name" stroke="#4a5180" fontSize={11} />
              <YAxis domain={[0, 1]} stroke="#4a5180" fontSize={11} />
              <Tooltip
                contentStyle={{ background: '#12151f', border: '1px solid #1e2235', borderRadius: 8 }}
                labelStyle={{ color: '#eef0f8' }}
              />
              <ReferenceLine y={0.5} stroke="#fbbf2444" strokeDasharray="4 4" />
              <Line type="monotone" dataKey="score" stroke="#6366f1" strokeWidth={2} dot={{ r: 4, fill: '#6366f1' }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Results table */}
      {results.length > 0 && (
        <div style={{
          background: 'var(--surface)',
          border: '1px solid var(--border)',
          borderRadius: 10,
          overflow: 'hidden',
        }}>
          <div style={{ padding: '12px 16px', borderBottom: '1px solid var(--border)', fontSize: 12, color: 'var(--muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            Per-case results
          </div>
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
              <thead>
                <tr style={{ background: 'var(--surface2)' }}>
                  {['#', 'Prompt', 'Expected', 'Actual output', 'Score', 'Passed', 'Latency'].map(h => (
                    <th key={h} style={{ padding: '8px 12px', textAlign: 'left', color: 'var(--muted)', fontWeight: 600, whiteSpace: 'nowrap' }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {results.map((r, i) => (
                  <tr key={r.id} style={{ borderTop: '1px solid var(--border)' }}>
                    <td style={{ padding: '8px 12px', color: 'var(--muted)' }}>{i + 1}</td>
                    <td style={{ padding: '8px 12px', maxWidth: 180, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {r.test_case_id.slice(0, 8)}…
                    </td>
                    <td style={{ padding: '8px 12px', color: 'var(--cyan)' }}>—</td>
                    <td style={{ padding: '8px 12px', maxWidth: 220, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', color: 'var(--text)' }}>
                      {r.actual_output}
                    </td>
                    <td style={{ padding: '8px 12px', fontWeight: 700, color: r.score >= 0.8 ? 'var(--green)' : r.score >= 0.5 ? 'var(--yellow)' : 'var(--red)' }}>
                      {r.score.toFixed(2)}
                    </td>
                    <td style={{ padding: '8px 12px' }}>
                      <span style={{ color: r.passed ? 'var(--green)' : 'var(--red)' }}>
                        {r.passed ? '✓' : '✗'}
                      </span>
                    </td>
                    <td style={{ padding: '8px 12px', color: 'var(--muted)', whiteSpace: 'nowrap' }}>
                      {r.latency_ms ? `${r.latency_ms}ms` : '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {run.status === 'running' && (
        <div style={{ color: 'var(--cyan)', marginTop: 24, fontSize: 14 }}>
          ⟳ Evaluating… results will appear when complete
        </div>
      )}
    </div>
  )
}
