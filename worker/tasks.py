"""
execute_eval_run — the core eval pipeline task.

Flow:
  1. Fetch run + test cases from Postgres
  2. Set run status = running
  3. For each test case:
     a. POST to LLM endpoint (OpenAI-compatible /v1/chat/completions)
     b. Extract response text
     c. Run configured evaluator
     d. Write Result row
  4. Compute aggregate stats (avg_score, pass_rate)
  5. Set run status = completed (or failed on unrecoverable error)
"""

import logging
import time
import uuid
from datetime import datetime, timezone

import httpx
from celery import shared_task
from sqlmodel import Session

from api.database import engine
from api.models.result import Result
from api.models.run import Run
from api.services import run_service, test_case_service
from evaluators import get_evaluator

logger = logging.getLogger("lumen.worker")


@shared_task(
    name="worker.tasks.execute_eval_run",
    bind=True,
    max_retries=2,
    default_retry_delay=10,
)
def execute_eval_run(self, run_id: str) -> dict:
    logger.info(f"Starting eval run {run_id}")

    with Session(engine) as session:
        run = run_service.get_run(session, uuid.UUID(run_id))
        if not run:
            logger.error(f"Run {run_id} not found")
            return {"status": "error", "reason": "run not found"}

        # Mark as running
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
            return {"status": "failed", "reason": "no test cases"}

        scores = []
        passed_count = 0

        for tc in test_cases:
            actual_output, latency_ms, input_tokens, output_tokens = _call_llm(
                endpoint_url=run.endpoint_url,
                model_name=run.model_name,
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

            logger.info(
                f"  [{score.evaluator}] TC {tc.id} → "
                f"score={score.value:.2f} passed={score.passed} | {score.reason}"
            )

        # Aggregate
        avg_score = sum(scores) / len(scores) if scores else 0.0
        pass_rate = passed_count / len(scores) if scores else 0.0

        run.status = "completed"
        run.completed_at = datetime.now(timezone.utc)
        run.total_cases = len(scores)
        run.passed_cases = passed_count
        run.avg_score = avg_score
        run.pass_rate = pass_rate
        session.add(run)
        session.commit()

        logger.info(
            f"Run {run_id} completed: "
            f"avg_score={avg_score:.3f} pass_rate={pass_rate:.2%} "
            f"({passed_count}/{len(scores)} passed)"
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
    prompt: str,
    timeout: int = 60,
) -> tuple[str, int, int, int]:
    """
    Call an OpenAI-compatible /v1/chat/completions endpoint.
    Returns (actual_output, latency_ms, input_tokens, output_tokens).
    On error, returns an error string with 0 tokens.
    """
    payload = {
        "model": model_name,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }
    start = time.time()
    try:
        with httpx.Client(timeout=timeout) as client:
            resp = client.post(
                f"{endpoint_url}/v1/chat/completions",
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()

        latency_ms = int((time.time() - start) * 1000)
        content = (
            data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
        )
        usage = data.get("usage", {})
        return (
            content,
            latency_ms,
            usage.get("prompt_tokens", 0),
            usage.get("completion_tokens", 0),
        )
    except Exception as e:
        latency_ms = int((time.time() - start) * 1000)
        logger.error(f"LLM call failed: {e}")
        return f"[LLM ERROR: {e}]", latency_ms, 0, 0
