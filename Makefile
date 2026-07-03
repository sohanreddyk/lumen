.PHONY: install run worker test lint clean docker-build k8s-up k8s-down k8s-status

install:
	pip install -r requirements.txt

run:
	uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

worker:
	PYTORCH_ENABLE_MPS_FALLBACK=1 celery -A worker.celery_app worker --loglevel=info --pool=solo

infra-up:
	docker compose -f deploy/docker-compose.yml up -d

infra-down:
	docker compose -f deploy/docker-compose.yml down

infra-logs:
	docker compose -f deploy/docker-compose.yml logs -f

docker-build:
	docker build -t lumen:latest .

k8s-up:
	kubectl apply -f deploy/k8s/namespace.yaml
	kubectl apply -f deploy/k8s/configmap.yaml
	kubectl apply -f deploy/k8s/postgres.yaml
	kubectl apply -f deploy/k8s/redis.yaml
	kubectl apply -f deploy/k8s/api.yaml
	kubectl apply -f deploy/k8s/worker.yaml

k8s-down:
	kubectl delete namespace lumen

k8s-status:
	kubectl get all -n lumen

test:
	pytest tests/ -v

lint:
	ruff check .

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
