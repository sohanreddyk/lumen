"""
Prometheus metrics for Lumen.

Mirrors the same discipline as Helmsman:
- Counters for totals
- Histograms for latency distributions
- Gauges for current state

All metrics use the lumen_ prefix.
"""

from prometheus_client import Counter, Histogram, Gauge, REGISTRY

# ── Eval runs ────────────────────────────────────────────────────────────────

eval_runs_total = Counter(
    "lumen_eval_runs_total",
    "Total number of eval runs triggered",
    ["status"],  # completed / failed
)

eval_run_duration_seconds = Histogram(
    "lumen_eval_run_duration_seconds",
    "Time taken to complete an eval run (seconds)",
    buckets=[1, 2, 5, 10, 30, 60, 120, 300],
)

# ── Test cases ────────────────────────────────────────────────────────────────

eval_cases_total = Counter(
    "lumen_eval_cases_total",
    "Total number of test cases evaluated",
    ["evaluator", "passed"],  # passed: true / false
)

eval_case_score = Histogram(
    "lumen_eval_case_score",
    "Distribution of eval scores per evaluator",
    ["evaluator"],
    buckets=[0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
)

# ── LLM calls ────────────────────────────────────────────────────────────────

llm_call_duration_seconds = Histogram(
    "lumen_llm_call_duration_seconds",
    "Time taken for a single LLM inference call (seconds)",
    ["model", "provider"],
    buckets=[0.1, 0.5, 1, 2, 5, 10, 30, 60],
)

llm_call_errors_total = Counter(
    "lumen_llm_call_errors_total",
    "Total number of failed LLM calls",
    ["model"],
)

llm_tokens_total = Counter(
    "lumen_llm_tokens_total",
    "Total tokens used across all LLM calls",
    ["model", "type"],  # type: input / output
)

# ── API requests ──────────────────────────────────────────────────────────────

api_requests_total = Counter(
    "lumen_api_requests_total",
    "Total HTTP requests to the Lumen API",
    ["method", "path", "status"],
)

api_request_duration_seconds = Histogram(
    "lumen_api_request_duration_seconds",
    "HTTP request latency",
    ["method", "path"],
    buckets=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5],
)

# ── Worker ────────────────────────────────────────────────────────────────────

worker_active_runs = Gauge(
    "lumen_worker_active_runs",
    "Number of eval runs currently being processed by workers",
)
