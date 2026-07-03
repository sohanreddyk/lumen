"""
Prometheus metrics for Lumen.

- Counters for totals
- Histograms for latency distributions  
- Gauges for current state

All metrics use the lumen_ prefix.
Worker metrics (eval_runs_total, llm_call_*) are emitted from the worker
process. API metrics (api_requests_total, api_request_duration_seconds)
are emitted from the API process. In a multi-process deployment, use a
Prometheus Pushgateway to aggregate worker metrics.
"""

from prometheus_client import Counter, Histogram, Gauge

# ── Eval runs ─────────────────────────────────────────────────────────────────

eval_runs_total = Counter(
    "lumen_eval_runs_total",
    "Total number of eval runs by final status",
    ["status"],  # completed / failed
)

eval_run_duration_seconds = Histogram(
    "lumen_eval_run_duration_seconds",
    "End-to-end eval run duration in seconds",
    buckets=[1, 2, 5, 10, 30, 60, 120, 300],
)

# ── Test cases ────────────────────────────────────────────────────────────────

eval_cases_total = Counter(
    "lumen_eval_cases_total",
    "Total number of individual test cases evaluated",
    ["evaluator", "passed"],  # passed: "true" / "false"
)

eval_case_score = Histogram(
    "lumen_eval_case_score",
    "Score distribution per evaluator (0.0–1.0)",
    ["evaluator"],
    buckets=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
)

# ── LLM calls ────────────────────────────────────────────────────────────────

llm_call_duration_seconds = Histogram(
    "lumen_llm_call_duration_seconds",
    "Latency of a single LLM inference call in seconds",
    ["model", "provider"],
    buckets=[0.1, 0.5, 1, 2, 5, 10, 30, 60],
)

llm_call_errors_total = Counter(
    "lumen_llm_call_errors_total",
    "Total failed LLM calls",
    ["model"],
)

llm_tokens_total = Counter(
    "lumen_llm_tokens_total",
    "Cumulative tokens consumed across all LLM calls",
    ["model", "type"],  # type: "input" / "output"
)

# ── API requests ──────────────────────────────────────────────────────────────

api_requests_total = Counter(
    "lumen_api_requests_total",
    "Total HTTP requests received by the Lumen API",
    ["method", "path", "status"],
)

api_request_duration_seconds = Histogram(
    "lumen_api_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
    buckets=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5],
)

# ── Worker ────────────────────────────────────────────────────────────────────

worker_active_runs = Gauge(
    "lumen_worker_active_runs",
    "Number of eval runs currently in-flight across all workers",
)
