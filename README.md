# Lumen

**Distributed AI Evaluation & Reliability Platform**

AI systems fail silently. Lumen continuously evaluates LLM outputs, tracks
quality as time-series metrics, detects model regressions using statistical
testing, and alerts when quality drops below a threshold.

> Think: Prometheus + Grafana for LLM output quality.

---

## What this demonstrates

| Area | What Lumen shows |
|---|---|
| Backend engineering | FastAPI, async middleware, PostgreSQL schema design, REST API |
| Distributed systems | Celery async pipeline, Redis queue, stateless workers, backpressure |
| AI/ML systems | 5 evaluator types, embedding similarity, LLM-as-judge, regression detection |
| Statistics | Mann-Whitney U test, effect size, confidence-gated significance testing |
| Observability | Prometheus metrics, Grafana dashboards, structured logging |
| Kubernetes | Deployments, HPA (2-6 replicas), liveness/readiness probes |

---

## Architecture

```
POST /api/runs
  │
  ▼
FastAPI → Postgres (Run row, status=pending)
  │
  ▼
Celery task → Redis queue
  │
  ▼
Worker
  ├── call LLM endpoint (OpenAI-compatible)
  ├── run evaluator (exact_match / keyword / regex / embedding / llm_judge)
  ├── write Results to Postgres
  ├── detect regression vs previous run (Mann-Whitney U)
  └── fire alerts if pass_rate < threshold

POST /api/mirror/{suite_id}          ← live traffic mirroring
  ├── forward to real LLM (zero latency)
  └── BackgroundTask: write Result asynchronously
```

See [docs/architecture.md](docs/architecture.md) for full design doc.

---

## Evaluators

| Name | Method | When to use |
|---|---|---|
| `exact_match` | Substring match | Factual Q&A, deterministic outputs |
| `keyword` | Keyword hit rate | Multi-concept answers |
| `regex` | Pattern match | Structured outputs, formats |
| `embedding_similarity` | Cosine sim (MiniLM 384-dim) | Paraphrased correct answers |
| `llm_judge` | LLM scores vs rubric | Open-ended, subjective quality |

---

## Stack

| Layer | Technology |
|---|---|
| API | Python 3.13, FastAPI, Pydantic, SQLModel |
| Queue | Celery, Redis 7 |
| Database | PostgreSQL 16 |
| Embeddings | sentence-transformers (`all-MiniLM-L6-v2`) |
| Statistics | scipy (Mann-Whitney U) |
| Dashboard | React, TypeScript, Recharts |
| Observability | Prometheus, Grafana |
| Deployment | Docker Compose, Kubernetes (HPA) |

---

## Quick start

```bash
git clone https://github.com/sohanreddyk/lumen
cd lumen

python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Start Postgres + Redis
docker compose -f deploy/docker-compose.yml up -d postgres redis

# Run API
make run

# Run worker (separate tab)
make worker

# Run dashboard (separate tab)
cd frontend && npm install && npm run dev
```

API: http://localhost:8000  
Docs: http://localhost:8000/docs  
Dashboard: http://localhost:3000

---

## Full stack (Docker Compose)

```bash
cd deploy
docker compose up --build -d
```

Starts: API + worker + Postgres + Redis + Prometheus + Grafana.

---

## Kubernetes

```bash
make docker-build
make k8s-up
make k8s-status
curl localhost:30800/healthz
```

Deploys 2 API replicas + 1 worker + Postgres + Redis in the `lumen` namespace,
with HPA scaling 2→6 on CPU.

---

## API reference

| Method | Path | Description |
|---|---|---|
| POST | `/api/suites` | Create eval suite |
| POST | `/api/suites/{id}/test-cases` | Add test case |
| POST | `/api/runs` | Trigger eval run (async) |
| GET | `/api/runs/{id}` | Get run status + aggregate scores |
| GET | `/api/runs/{id}/results` | Per-test-case results |
| GET | `/api/suites/{id}/regression?run_a=&run_b=` | Regression report |
| GET | `/api/alerts` | List alerts |
| POST | `/api/mirror/{suite_id}` | Live traffic mirror |
| GET | `/metrics` | Prometheus exposition |

---

## Build roadmap

- [x] Phase 1 — FastAPI skeleton, Postgres, Redis, Docker Compose
- [x] Phase 2 — Eval suites + test cases CRUD
- [x] Phase 3 — Run model + creation API
- [x] Phase 4 — Celery worker + async eval pipeline
- [x] Phase 5 — React dashboard with live polling
- [x] Phase 6 — Regression detection + Mann-Whitney U
- [x] Phase 7 — Prometheus metrics + Grafana
- [x] Phase 8 — In-app alerts
- [x] Phase 9 — Embedding similarity evaluator
- [x] Phase 10 — LLM-as-judge evaluator
- [x] Phase 11 — Live traffic mirroring
- [x] Phase 12 — Full Docker Compose
- [x] Phase 13 — Kubernetes + HPA
- [x] Phase 14 — Architecture docs + interview story
