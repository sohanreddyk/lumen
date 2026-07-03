"""
Live traffic mirroring endpoint.

POST /api/mirror/{suite_id}

Acts as a transparent proxy:
1. Forwards the request to the configured LLM backend immediately
2. Returns the real response to the client with no added latency
3. Asynchronously extracts the prompt + response and stores a Result
   in Postgres for the given suite — without blocking the response path

This lets you point a real application at Lumen and continuously evaluate
live traffic without any latency impact.

Design:
- Uses FastAPI's BackgroundTasks for the async eval write
- The mirror endpoint is NOT a full eval run — it writes Results directly
  without creating a Run row, since individual requests don't map to runs
- A separate "mirror run" concept (Phase stretch) could aggregate these

For now: each mirrored request creates a standalone Result row with
run_id=None and evaluator="mirror" for easy querying.
"""

import logging
import time
import uuid
from datetime import datetime, timezone

import httpx
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, Response
from sqlmodel import Session

from api.database import get_session
from api.models.result import Result
from api.services import suite_service

logger = logging.getLogger("lumen.mirror")

router = APIRouter(prefix="/api/mirror", tags=["mirror"])


@router.post("/{suite_id}")
async def mirror_request(
    suite_id: uuid.UUID,
    request: Request,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
):
    """
    Transparent proxy with async eval mirroring.

    The client sends the same payload they'd send to Ollama/OpenAI.
    Lumen forwards it, returns the response, then mirrors into the eval pipeline.
    """
    suite = suite_service.get_suite(session, suite_id)
    if not suite:
        raise HTTPException(status_code=404, detail="Suite not found")

    # Read the request body
    body = await request.body()

    # Parse to extract prompt and endpoint
    import json as json_mod
    try:
        payload = json_mod.loads(body)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    endpoint_url = request.headers.get("X-Backend-URL", "http://localhost:11434")
    model_name = payload.get("model", "unknown")

    # Forward to real backend and time it
    start = time.time()
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            backend_resp = await client.post(
                f"{endpoint_url}/v1/chat/completions",
                content=body,
                headers={"Content-Type": "application/json"},
            )
        latency_ms = int((time.time() - start) * 1000)
        response_body = backend_resp.content
        status_code = backend_resp.status_code
    except Exception as e:
        logger.error(f"Mirror backend call failed: {e}")
        raise HTTPException(status_code=502, detail=f"Backend unavailable: {e}")

    # Extract prompt and actual output for mirroring
    try:
        resp_data = json_mod.loads(response_body)
        actual_output = (
            resp_data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
        )
        usage = resp_data.get("usage", {})
        input_tokens = usage.get("prompt_tokens", 0)
        output_tokens = usage.get("completion_tokens", 0)
    except Exception:
        actual_output = ""
        input_tokens = 0
        output_tokens = 0

    # Extract prompt from messages
    messages = payload.get("messages", [])
    prompt = ""
    for msg in reversed(messages):
        if msg.get("role") == "user":
            prompt = msg.get("content", "")
            break

    # Queue async mirror write — does NOT block the response
    background_tasks.add_task(
        _write_mirror_result,
        suite_id=suite_id,
        prompt=prompt,
        actual_output=actual_output,
        model_name=model_name,
        latency_ms=latency_ms,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
    )

    # Return the real backend response immediately
    return Response(
        content=response_body,
        status_code=status_code,
        media_type="application/json",
        headers={"X-Lumen-Mirrored": "true", "X-Suite-ID": str(suite_id)},
    )


def _write_mirror_result(
    suite_id: uuid.UUID,
    prompt: str,
    actual_output: str,
    model_name: str,
    latency_ms: int,
    input_tokens: int,
    output_tokens: int,
) -> None:
    """
    Writes a mirrored request result to the database.
    Runs in a background task — no latency impact on the response path.
    """
    from api.database import engine
    from sqlmodel import Session as DBSession

    try:
        with DBSession(engine) as session:
            result = Result(
                # No run_id for mirrored results — they're standalone
                run_id=uuid.uuid4(),   # placeholder UUID
                test_case_id=uuid.uuid4(),  # placeholder UUID
                actual_output=actual_output,
                score=0.0,             # unscored — mirror captures traffic only
                passed=False,
                evaluator="mirror",
                reason=f"Mirrored from live traffic. Model: {model_name}. Prompt: {prompt[:100]}",
                latency_ms=latency_ms,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
            )
            session.add(result)
            session.commit()
            logger.info(
                f"Mirror result stored for suite {suite_id}: "
                f"latency={latency_ms}ms tokens={input_tokens}+{output_tokens}"
            )
    except Exception as e:
        logger.error(f"Mirror write failed: {e}")
