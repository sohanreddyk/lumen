import type { Run } from '../types'

interface Props { status: Run['status'] }

const colors: Record<Run['status'], string> = {
  pending:   '#fbbf24',
  running:   '#22d3ee',
  completed: '#34d399',
  failed:    '#f87171',
}

export default function StatusBadge({ status }: Props) {
  return (
    <span style={{
      display: 'inline-block',
      padding: '2px 10px',
      borderRadius: 99,
      fontSize: 11,
      fontWeight: 700,
      letterSpacing: '0.05em',
      textTransform: 'uppercase',
      color: colors[status],
      border: `1px solid ${colors[status]}44`,
      background: `${colors[status]}18`,
    }}>
      {status}
    </span>
  )
}
