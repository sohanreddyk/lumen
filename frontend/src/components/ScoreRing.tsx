interface Props {
  value: number   // 0.0 – 1.0
  size?: number
}

export default function ScoreRing({ value, size = 48 }: Props) {
  const r = (size - 6) / 2
  const circ = 2 * Math.PI * r
  const offset = circ * (1 - value)
  const color = value >= 0.8 ? '#34d399' : value >= 0.5 ? '#fbbf24' : '#f87171'

  return (
    <svg width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
      <circle cx={size/2} cy={size/2} r={r} fill="none" stroke="#1e2235" strokeWidth={5} />
      <circle
        cx={size/2} cy={size/2} r={r}
        fill="none"
        stroke={color}
        strokeWidth={5}
        strokeDasharray={circ}
        strokeDashoffset={offset}
        strokeLinecap="round"
        style={{ transition: 'stroke-dashoffset 0.4s ease' }}
      />
      <text
        x={size/2} y={size/2}
        textAnchor="middle"
        dominantBaseline="central"
        style={{ transform: 'rotate(90deg)', transformOrigin: `${size/2}px ${size/2}px` }}
        fill={color}
        fontSize={size * 0.22}
        fontWeight={700}
      >
        {Math.round(value * 100)}%
      </text>
    </svg>
  )
}
