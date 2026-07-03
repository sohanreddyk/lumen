# Lumen — Architecture

## Overview

Lumen is a distributed AI evaluation and reliability platform. It continuously
scores LLM outputs across evaluation suites, detects model regressions using
statistical testing, tracks quality as time-series metrics, and alerts when
quality drops below a threshold.

> Think: Prometheus + Grafana for LLM output quality instead of infrastructure metrics.

---

## The Problem

LLM systems fail silently. A model upgrade regresses answer quality. A prompt
change degrades accuracy on edge cases. Output quality drifts over time. There
is no standard way to detect this before users complain. Infrastructure teams
have Prometheus for latency — almost nobody has the equivalent for output quality.
Lumen is that system.

---

## Request Lifecycle — Eval Pipeline

```
POST /api/runs
  │
  ▼
RunService.create_run()       writes Run row (status=pending)
  │
  ▼
Celery task enqueued          execute_eval_run(run_id) → Redis queue
  │
  ▼
Worker picks up task
  │
  ├── fetch run + config from Postgres
  ├── set run status = running
  │
  ├── for each test_case:
  │     ├── POST /v1/chat/completions  (OpenAI-compatible LLM endpoint)
  │     ├── run configured evaluator
  │     │     ├── ExactMatch    — substring match, O(1)
  │     │     ├── Keyword       — keyword hit rate
  │     │     ├── Regex         — pattern match
  │     │     ├── Embedding     — cosine similarity (sentence-transformers)
  │     │     └── LLMJudge      — structured JSON score from judge LLM
  │     └── write Result row to Postgres
  │
  ├── compute aggregate (avg_score, pass_rate)
  ├── run regression detection vs previous run
  ├── fire alerts if thresholds breached
  └── set run status = completed
```

---

## Request Lifecycle — Live Traffic Mirror

```
POST /api/mirror/{suite_id}
  │
  ├── forward request to real LLM backend  ← zero latency impact
  ├── return real response to client immediately
  └── BackgroundTask: write Result to Postgres asynchronously
```

---

## Components

### API Layer (`api/`)
FastAPI with async middleware. Routers for suites, test cases, runs, results,
regression analysis, alerts, and live traffic mirroring. Prometheus middleware
instruments every request with latency histograms and request counters.

### Worker (`worker/`)
Celery workers backed by Redis. Stateless — all state read from Postgres at
task start. `--pool=solo` on macOS to avoid PyTorch MPS fork conflicts.
`task_acks_late=True` ensures tasks are not lost if the worker crashes mid-execution.

### Evaluators (`evaluators/`)
Pluggable evaluator registry. Each evaluator implements
`evaluate(input, expected, actual, config) → Score(value, passed, reason)`.

| Evaluator | Method | Speed | Accuracy |
|---|---|---|---|
| exact_match | Substring match | instant | Low |
| keyword | Keyword hit rate | instant | Low |
| regex | Pattern match | instant | Medium |
| embedding_similarity | Cosine sim (MiniLM) | ~2s | High |
| llm_judge | LLM scores vs rubric | ~5s | Highest |

### Regression Detection (`analysis/`)
Compares two completed runs on the same suite.

Simple: flag if mean score drops > threshold (default 5%).
Statistical: Mann-Whitney U test on score distributions. Returns p-value and
rank-biserial effect size. Significant if p < 0.05 and effect_size > 0.2.
Gated on n >= 5 to avoid spurious results on small suites.

### Database (`api/models/`)
PostgreSQL via SQLModel. Schema: suites → test_cases → runs → results → alerts.

### Metrics (`metrics/`)
Prometheus counters and histograms. Exposed at `/metrics`. API-side metrics
work cross-process. Worker metrics are in-process only — known limitation;
production fix is Pushgateway or Redis-backed counters.

---

## Design Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Language | Python + FastAPI | Eval ecosystem (scipy, sentence-transformers) is Python-native. |
| Queue | Celery + Redis | Retry semantics, scheduling, result backend out of the box. |
| ORM | SQLModel | SQLAlchemy + Pydantic in one class definition. |
| Embedding model | all-MiniLM-L6-v2 | 80MB, CPU-friendly, no API key. Lazy singleton. |
| Worker pool | solo (macOS) | Avoids PyTorch MPS fork conflicts (SIGABRT). |
| Statistical test | Mann-Whitney U | Non-parametric, appropriate for bounded [0,1] score distributions. |

---

## Known Limitations

| Limitation | Production Fix |
|---|---|
| Worker metrics not shared with API | Prometheus Pushgateway |
| Mann-Whitney U requires n>=5 | Document minimum suite size |
| Mirror results not tied to eval runs | Add MirrorRun aggregation table |
| Single Postgres instance | Postgres HA with replication |
