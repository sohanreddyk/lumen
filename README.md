# Lumen

**Distributed AI Evaluation & Reliability Platform**

AI systems fail silently. Lumen continuously evaluates LLM outputs, tracks quality as time-series metrics, detects model regressions, and alerts when quality drops below a threshold.

> Think: Prometheus + Grafana for LLM output quality.

---

## Quick start

```bash
# 1. Clone and set up environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# 2. Start Postgres + Redis
make infra-up

# 3. Run the API
make run
```

API: http://localhost:8000
Docs: http://localhost:8000/docs

---

## Stack

| Layer | Technology |
|---|---|
| API | Python, FastAPI, Pydantic |
| Database | PostgreSQL, SQLModel, Alembic |
| Queue | Redis, Celery |
| Evaluators | Exact match, Keyword, Regex, Embedding similarity, LLM-as-judge |
| Dashboard | React, TypeScript, Recharts |
| Observability | Prometheus |
| Deployment | Docker Compose, Kubernetes |

---

## Build roadmap

- [x] Phase 1 — Backend skeleton, database, Docker Compose
- [ ] Phase 2 — Eval suites + test cases CRUD
- [ ] Phase 3 — Run creation API
- [ ] Phase 4 — Celery worker + async eval pipeline
- [ ] Phase 5 — Basic evaluators
- [ ] Phase 6 — LLM endpoint integration
- [ ] Phase 7 — Results + time-series metrics
- [ ] Phase 8 — React dashboard
- [ ] Phase 9 — Regression detection
- [ ] Phase 10 — Alerts
- [ ] Phase 11 — Embedding similarity evaluator
- [ ] Phase 12 — LLM-as-judge evaluator
- [ ] Phase 13 — Live traffic mirroring
- [ ] Phase 14 — Full Docker Compose
- [ ] Phase 15 — Kubernetes
- [ ] Phase 16 — Docs + interview story
