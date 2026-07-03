import { useState } from 'react'
import { createRun } from '../api'
import type { Suite } from '../types'

interface Props {
  suite: Suite
  onClose: () => void
  onCreated: () => void
}

export default function NewRunModal({ suite, onClose, onCreated }: Props) {
  const [modelName, setModelName] = useState('llama3.2:1b')
  const [endpointUrl, setEndpointUrl] = useState('http://localhost:11434')
  const [evaluator, setEvaluator] = useState('exact_match')
  const [threshold, setThreshold] = useState('0.7')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const submit = async () => {
    setLoading(true)
    setError('')
    try {
      await createRun({
        suite_id: suite.id,
        model_name: modelName,
        endpoint_url: endpointUrl,
        evaluator,
        pass_threshold: parseFloat(threshold),
      })
      onCreated()
    } catch {
      setError('Failed to create run. Check the API is running.')
    } finally {
      setLoading(false)
    }
  }

  const inputStyle: React.CSSProperties = {
    width: '100%',
    background: 'var(--surface)',
    border: '1px solid var(--border)',
    borderRadius: 6,
    padding: '8px 10px',
    color: 'var(--bright)',
    fontSize: 13,
    marginTop: 4,
    outline: 'none',
  }

  const labelStyle: React.CSSProperties = {
    display: 'block',
    fontSize: 12,
    color: 'var(--muted)',
    marginBottom: 12,
    textTransform: 'uppercase',
    letterSpacing: '0.05em',
  }

  const evaluatorDescriptions: Record<string, string> = {
    exact_match:          'Pass if expected text found in output (fastest)',
    keyword:              'Pass if configured keywords found',
    regex:                'Pass if regex pattern matches',
    embedding_similarity: 'Semantic similarity via sentence-transformers',
    llm_judge:            'LLM scores response against rubric (most accurate, slowest)',
  }

  return (
    <div style={{
      position: 'fixed', inset: 0,
      background: 'rgba(0,0,0,0.6)',
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      zIndex: 100,
    }} onClick={onClose}>
      <div
        style={{
          background: 'var(--surface)',
          border: '1px solid var(--border)',
          borderRadius: 12,
          padding: 28,
          width: 440,
          maxWidth: '90vw',
        }}
        onClick={e => e.stopPropagation()}
      >
        <h3 style={{ color: 'var(--bright)', marginBottom: 20, fontWeight: 700 }}>
          New Eval Run — {suite.name}
        </h3>

        <label style={labelStyle}>
          Model name
          <input style={inputStyle} value={modelName} onChange={e => setModelName(e.target.value)} />
        </label>

        <label style={labelStyle}>
          Endpoint URL
          <input style={inputStyle} value={endpointUrl} onChange={e => setEndpointUrl(e.target.value)} />
        </label>

        <label style={labelStyle}>
          Evaluator
          <select style={inputStyle} value={evaluator} onChange={e => setEvaluator(e.target.value)}>
            <option value="exact_match">Exact Match</option>
            <option value="keyword">Keyword</option>
            <option value="regex">Regex</option>
            <option value="embedding_similarity">Embedding Similarity</option>
            <option value="llm_judge">LLM-as-Judge</option>
          </select>
          <div style={{ fontSize: 11, color: 'var(--muted)', marginTop: 4 }}>
            {evaluatorDescriptions[evaluator]}
          </div>
        </label>

        <label style={labelStyle}>
          Pass threshold (0–1)
          <input
            style={inputStyle}
            type="number" min="0" max="1" step="0.05"
            value={threshold}
            onChange={e => setThreshold(e.target.value)}
          />
        </label>

        {error && <div style={{ color: 'var(--red)', fontSize: 12, marginBottom: 12 }}>{error}</div>}

        <div style={{ display: 'flex', gap: 10, justifyContent: 'flex-end', marginTop: 8 }}>
          <button onClick={onClose} style={{
            background: 'transparent',
            border: '1px solid var(--border)',
            borderRadius: 6, padding: '8px 16px',
            color: 'var(--text)', cursor: 'pointer', fontSize: 13,
          }}>
            Cancel
          </button>
          <button onClick={submit} disabled={loading} style={{
            background: 'var(--accent)',
            border: 'none', borderRadius: 6,
            padding: '8px 20px',
            color: '#fff', cursor: 'pointer',
            fontSize: 13, fontWeight: 600,
            opacity: loading ? 0.6 : 1,
          }}>
            {loading ? 'Starting…' : 'Start Run'}
          </button>
        </div>
      </div>
    </div>
  )
}
