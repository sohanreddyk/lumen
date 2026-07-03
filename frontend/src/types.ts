export interface Suite {
  id: string
  name: string
  description: string | null
  created_at: string
  updated_at: string
}

export interface TestCase {
  id: string
  suite_id: string
  input_prompt: string
  expected_output: string | null
  rubric: string | null
  difficulty: string | null
  tags: string[] | null
  metadata_: Record<string, unknown> | null
  created_at: string
}

export interface Run {
  id: string
  suite_id: string
  model_name: string
  model_version: string | null
  provider: string
  endpoint_url: string
  status: 'pending' | 'running' | 'completed' | 'failed'
  triggered_by: string
  error_message: string | null
  config: Record<string, unknown> | null
  total_cases: number | null
  passed_cases: number | null
  avg_score: number | null
  pass_rate: number | null
  started_at: string | null
  completed_at: string | null
  created_at: string
}

export interface Result {
  id: string
  run_id: string
  test_case_id: string
  actual_output: string | null
  score: number
  passed: boolean
  evaluator: string
  reason: string | null
  latency_ms: number | null
  input_tokens: number | null
  output_tokens: number | null
  created_at: string
}
