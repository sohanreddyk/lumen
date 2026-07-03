import axios from 'axios'
import type { Suite, Run, Result, TestCase } from './types'

const api = axios.create({ baseURL: '' })

export const getSuites = (): Promise<Suite[]> =>
  api.get('/api/suites').then(r => r.data)

export const getSuite = (id: string): Promise<Suite> =>
  api.get(`/api/suites/${id}`).then(r => r.data)

export const getTestCases = (suiteId: string): Promise<TestCase[]> =>
  api.get(`/api/suites/${suiteId}/test-cases`).then(r => r.data)

export const getRuns = (suiteId?: string): Promise<Run[]> =>
  api.get('/api/runs', { params: suiteId ? { suite_id: suiteId } : {} }).then(r => r.data)

export const getRun = (id: string): Promise<Run> =>
  api.get(`/api/runs/${id}`).then(r => r.data)

export const getResults = (runId: string): Promise<Result[]> =>
  api.get(`/api/runs/${runId}/results`).then(r => r.data)

export const createRun = (payload: {
  suite_id: string
  model_name: string
  provider?: string
  endpoint_url?: string
  evaluator?: string
  pass_threshold?: number
}): Promise<Run> => api.post('/api/runs', payload).then(r => r.data)
