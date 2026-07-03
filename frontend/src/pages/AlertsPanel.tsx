import { useEffect, useState } from 'react'
import axios from 'axios'

interface Alert {
  id: string
  run_id: string
  suite_id: string
  alert_type: string
  severity: string
  message: string
  acknowledged: boolean
  created_at: string
}

const severityColor: Record<string, string> = {
  critical: '#f87171',
  warning:  '#fbbf24',
  info:     '#22d3ee',
}

const typeIcon: Record<string, string> = {
  pass_rate_drop:      '📉',
  regression_detected: '⚠',
  eval_failed:         '✗',
}

export default function AlertsPanel() {
  const [alerts, setAlerts] = useState<Alert[]>([])

  const fetchAlerts = () => {
    axios.get('/api/alerts').then(r => setAlerts(r.data))
  }

  useEffect(() => {
    fetchAlerts()
    const id = setInterval(fetchAlerts, 10000)
    return () => clearInterval(id)
  }, [])

  const acknowledge = async (id: string) => {
    await axios.patch(`/api/alerts/${id}/acknowledge`)
    fetchAlerts()
  }

  const unacked = alerts.filter(a => !a.acknowledged)
  const acked   = alerts.filter(a => a.acknowledged)

  return (
    <div style={{ padding: 24 }}>
      <h2 style={{ color: 'var(--bright)', fontWeight: 700, marginBottom: 20, fontSize: 16 }}>
        Alerts
        {unacked.length > 0 && (
          <span style={{
            marginLeft: 10, background: '#f87171', color: '#fff',
            borderRadius: 99, padding: '2px 8px', fontSize: 12, fontWeight: 700,
          }}>
            {unacked.length}
          </span>
        )}
      </h2>

      {alerts.length === 0 && (
        <div style={{ color: 'var(--muted)', fontSize: 13 }}>
          No alerts yet. Alerts fire when pass rate drops below 70% or a regression is detected.
        </div>
      )}

      {unacked.length > 0 && (
        <div style={{ marginBottom: 24 }}>
          <div style={{ fontSize: 11, color: 'var(--muted)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: 10 }}>
            Active ({unacked.length})
          </div>
          {unacked.map(alert => (
            <div key={alert.id} style={{
              background: 'var(--surface)',
              border: `1px solid ${severityColor[alert.severity]}44`,
              borderLeft: `4px solid ${severityColor[alert.severity]}`,
              borderRadius: 8,
              padding: '14px 16px',
              marginBottom: 10,
              display: 'flex',
              gap: 14,
              alignItems: 'flex-start',
            }}>
              <div style={{ fontSize: 18, flexShrink: 0 }}>
                {typeIcon[alert.alert_type] ?? '⚑'}
              </div>
              <div style={{ flex: 1 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                  <span style={{
                    fontSize: 11, fontWeight: 700, textTransform: 'uppercase',
                    color: severityColor[alert.severity],
                  }}>
                    {alert.severity}
                  </span>
                  <span style={{ fontSize: 11, color: 'var(--muted)' }}>
                    {alert.alert_type.replace(/_/g, ' ')}
                  </span>
                </div>
                <div style={{ fontSize: 13, color: 'var(--text)', lineHeight: 1.5 }}>
                  {alert.message}
                </div>
                <div style={{ fontSize: 11, color: 'var(--muted)', marginTop: 6 }}>
                  {new Date(alert.created_at).toLocaleString()}
                  {' · '}Run {alert.run_id.slice(0, 8)}
                </div>
              </div>
              <button
                onClick={() => acknowledge(alert.id)}
                style={{
                  background: 'transparent',
                  border: '1px solid var(--border)',
                  borderRadius: 6,
                  padding: '4px 10px',
                  color: 'var(--muted)',
                  cursor: 'pointer',
                  fontSize: 12,
                  flexShrink: 0,
                }}
              >
                Ack
              </button>
            </div>
          ))}
        </div>
      )}

      {acked.length > 0 && (
        <div>
          <div style={{ fontSize: 11, color: 'var(--muted)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: 10 }}>
            Acknowledged ({acked.length})
          </div>
          {acked.map(alert => (
            <div key={alert.id} style={{
              background: 'var(--surface)',
              border: '1px solid var(--border)',
              borderRadius: 8,
              padding: '12px 16px',
              marginBottom: 8,
              opacity: 0.5,
              display: 'flex',
              gap: 12,
            }}>
              <div style={{ fontSize: 16 }}>{typeIcon[alert.alert_type] ?? '⚑'}</div>
              <div>
                <div style={{ fontSize: 12, color: 'var(--muted)' }}>
                  {alert.alert_type.replace(/_/g, ' ')} · {new Date(alert.created_at).toLocaleString()}
                </div>
                <div style={{ fontSize: 13, color: 'var(--text)', marginTop: 2 }}>{alert.message}</div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
