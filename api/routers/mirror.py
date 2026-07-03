import logging
import time
import uuid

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

    Forwards the request to the real LLM backend and returns the response
    immediately. Asynchronously writes the prompt + response to Postgres
    for auditing and latency tracking — zero latency impact on the caller.
    """
    suite = suite_service.get_suite(session, suite_id)
    if not suite:
        raise HTTPException(status_code=404, detail="Suite not found")

    body = await request.body()

    import json as json_mod
    try:
        payload = json_mod.loads(body)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    endpoint_url = request.headers.get("X-Backend-URL", "http://localhost:11434")
    model_name = payload.get("model", "unknown")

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

    messages = payload.get("messages", [])
    prompt = ""
    for msg in reversed(messages):
        if msg.get("role") == "user":
            prompt = msg.get("content", "")
            break

    background_tasks.add_task(
        _write_mirror_result,
        prompt=prompt,
        actual_output=actual_output,
        model_name=model_name,
        latency_ms=latency_ms,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
    )

    return Response(
        content=response_body,
        status_code=status_code,
        media_type="application/json",
        headers={"X-Lumen-Mirrored": "true", "X-Suite-ID": str(suite_id)},
    )


def _write_mirror_result(
    prompt: str,
    actual_output: str,
    model_name: str,
    latency_ms: int,
    input_tokens: int,
    output_tokens: int,
) -> None:
    from api.database import engine
    from sqlmodel import Session as DBSession

    try:
        with DBSession(engine) as session:
            result = Result(
                run_id=None,        # mirrored results are standalone
                test_case_id=None,
                actual_output=actual_output,
                score=0.0,
                passed=False,
                evaluator="mirror",
                reason=f"Mirrored traffic. Model: {model_name}. Prompt: {prompt[:100]}",
                latency_ms=latency_ms,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
            )
            session.add(result)
            session.commit()
            logger.info(f"Mirror result stored: {latency_ms}ms {input_tokens}+{output_tokens} tokens")
    except Exception as e:
        logger.error(f"Mirror write failed: {e}")
