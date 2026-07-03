import logging
import time
import uuid
from datetime import datetime, timezone

import httpx
from celery import shared_task
from sqlmodel import Session

from api.database import engine
from api.models.result import Result
from api.services import run_service, test_case_service
from evaluators import get_evaluator
from metrics.prometheus import (
    eval_runs_total,
    eval_run_duration_seconds,
    eval_cases_total,
    eval_case_score,
    llm_call_duration_seconds,
    llm_call_errors_total,
    llm_tokens_total,
    worker_active_runs,
)

logger = logging.getLogger("lumen.worker")


@shared_task(
    name="worker.tasks.execute_eval_run",
    bind=True,
    max_retries=2,
    default_retry_delay=10,
)
def execute_eval_run(self, run_id: str) -> dict:
    logger.info(f"Starting eval run {run_id}")
    worker_active_runs.inc()
    run_start = time.time()

    with Session(engine) as session:
        run = run_service.get_run(session, uuid.UUID(run_id))
        if not run:
            worker_active_runs.dec()
            logger.error(f"Run {run_id} not found")
            return {"status": "error", "reason": "run not found"}

        run.status = "running"
        run.started_at = datetime.now(timezone.utc)
        session.add(run)
        session.commit()

        config = run.config or {}
        evaluator_name = config.get("evaluator", "exact_match")
        evaluator = get_evaluator(evaluator_name)

        test_cases = test_case_service.list_test_cases(session, run.suite_id)
        if not test_cases:
            run.status = "failed"
            run.error_message = "No test cases found for suite"
            run.completed_at = datetime.now(timezone.utc)
            session.add(run)
            session.commit()
            eval_runs_total.labels(status="failed").inc()
            worker_active_runs.dec()
            return {"status": "failed", "reason": "no test cases"}

        scores = []
        passed_count = 0

        for tc in test_cases:
            actual_output, latency_ms, input_tokens, output_tokens = _call_llm(
                endpoint_url=run.endpoint_url,
                model_name=run.model_name,
                provider=run.provider,
                prompt=tc.input_prompt,
            )

            score = evaluator.evaluate(
                input_prompt=tc.input_prompt,
                expected_output=tc.expected_output or "",
                actual_output=actual_output,
                config=config,
            )

            result = Result(
                run_id=run.id,
                test_case_id=tc.id,
                actual_output=actual_output,
                score=score.value,
                passed=score.passed,
                evaluator=score.evaluator,
                reason=score.reason,
                latency_ms=latency_ms,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
            )
            session.add(result)
            session.commit()

            scores.append(score.value)
            if score.passed:
                passed_count += 1

            # Emit per-case metrics
            eval_cases_total.labels(
                evaluator=evaluator_name,
                passed=str(score.passed).lower(),
            ).inc()
            eval_case_score.labels(evaluator=evaluator_name).observe(score.value)

            logger.info(
                f"  [{score.evaluator}] TC {tc.id} → "
                f"score={score.value:.2f} passed={score.passed}"
            )

        avg_score = sum(scores) / len(scores) if scores else 0.0
        pass_rate = passed_count / len(scores) if scores else 0.0
        run_duration = time.time() - run_start

        run.status = "completed"
        run.completed_at = datetime.now(timezone.utc)
        run.total_cases = len(scores)
        run.passed_cases = passed_count
        run.avg_score = avg_score
        run.pass_rate = pass_rate
        session.add(run)
        session.commit()

        # Emit run-level metrics
        eval_runs_total.labels(status="completed").inc()
        eval_run_duration_seconds.observe(run_duration)
        worker_active_runs.dec()

        logger.info(
            f"Run {run_id} completed in {run_duration:.1f}s: "
            f"avg_score={avg_score:.3f} pass_rate={pass_rate:.2%}"
        )

        return {
            "status": "completed",
            "run_id": run_id,
            "total": len(scores),
            "passed": passed_count,
            "avg_score": avg_score,
            "pass_rate": pass_rate,
        }


def _call_llm(
    endpoint_url: str,
    model_name: str,
    provider: str,
    prompt: str,
    timeout: int = 60,
) -> tuple[str, int, int, int]:
    payload = {
        "model": model_name,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }
    start = time.time()
    try:
        with httpx.Client(timeout=timeout) as client:
            resp = client.post(f"{endpoint_url}/v1/chat/completions", json=payload)
            resp.raise_for_status()
            data = resp.json()

        latency_s = time.time() - start
        latency_ms = int(latency_s * 1000)

        content = (
            data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
        )
        usage = data.get("usage", {})
        input_tok = usage.get("prompt_tokens", 0)
        output_tok = usage.get("completion_tokens", 0)

        # Emit LLM metrics
        llm_call_duration_seconds.labels(
            model=model_name, provider=provider
        ).observe(latency_s)
        llm_tokens_total.labels(model=model_name, type="input").inc(input_tok)
        llm_tokens_total.labels(model=model_name, type="output").inc(output_tok)

        return content, latency_ms, input_tok, output_tok

    except Exception as e:
        latency_ms = int((time.time() - start) * 1000)
        llm_call_errors_total.labels(model=model_name).inc()
        logger.error(f"LLM call failed: {e}")
        return f"[LLM ERROR: {e}]", latency_ms, 0, 0
