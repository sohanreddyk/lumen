"""
LLM-as-Judge evaluator.

Sends the input prompt, expected output, actual output, and rubric to
a configured LLM endpoint. The LLM returns a structured JSON score.

Handles truncated JSON from small models by extracting score/reasoning
with a regex fallback when full JSON parsing fails.
"""

import json
import logging
import re

import httpx

from evaluators.base import BaseEvaluator, Score

logger = logging.getLogger("lumen.evaluator.llm_judge")

JUDGE_SYSTEM_PROMPT = """You are an evaluator. Score the AI response.
Respond with ONLY this JSON (nothing else, no extra text):
{"score": 0.9, "reasoning": "one sentence"}

Score 0.0-1.0. 1.0=perfect, 0.0=wrong."""

JUDGE_USER_TEMPLATE = """Question: {input_prompt}
Expected: {expected_output}
Actual: {actual_output}
Rubric: {rubric}

JSON score:"""


def _extract_score_from_text(content: str) -> tuple[float, str]:
    """
    Fallback parser — extracts score and reasoning even from truncated JSON.
    Handles: missing closing brace, trailing text, markdown fences.
    """
    # Strip markdown fences
    content = re.sub(r'```[a-z]*\n?', '', content).strip()

    # Try to extract score with regex
    score_match = re.search(r'"score"\s*:\s*([0-9.]+)', content)
    reasoning_match = re.search(r'"reasoning"\s*:\s*"([^"]*)', content)

    if score_match:
        score = float(score_match.group(1))
        score = max(0.0, min(1.0, score))
        reasoning = reasoning_match.group(1) if reasoning_match else "Score extracted from partial response"
        return score, reasoning

    raise ValueError(f"Could not extract score from: {content[:100]}")


class LLMJudgeEvaluator(BaseEvaluator):
    name = "llm_judge"

    def evaluate(
        self,
        input_prompt: str,
        expected_output: str,
        actual_output: str,
        config: dict,
    ) -> Score:
        threshold = config.get("pass_threshold", 0.7)
        endpoint_url = config.get("endpoint_url", "http://localhost:11434")
        judge_model = config.get("judge_model", "llama3.2:1b")
        rubric = config.get("rubric") or "Does the actual output correctly answer the question?"
        timeout = config.get("judge_timeout", 60)

        if not actual_output or not actual_output.strip():
            return Score(value=0.0, passed=False,
                        reason="Actual output is empty", evaluator=self.name)

        user_message = JUDGE_USER_TEMPLATE.format(
            input_prompt=input_prompt,
            expected_output=expected_output or "Not specified",
            actual_output=actual_output,
            rubric=rubric,
        )

        try:
            with httpx.Client(timeout=timeout) as client:
                resp = client.post(
                    f"{endpoint_url}/v1/chat/completions",
                    json={
                        "model": judge_model,
                        "messages": [
                            {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
                            {"role": "user", "content": user_message},
                        ],
                        "temperature": 0,
                        "stream": False,
                    },
                )
                resp.raise_for_status()
                data = resp.json()

            content = (
                data.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
                .strip()
            )

            # Try full JSON parse first
            try:
                # Strip markdown fences
                clean = re.sub(r'```[a-z]*\n?', '', content).strip()
                # Fix truncated JSON — add closing brace if missing
                if clean.count('{') > clean.count('}'):
                    clean += '}'
                result = json.loads(clean)
                score_value = max(0.0, min(1.0, float(result.get("score", 0.0))))
                reasoning = result.get("reasoning", "No reasoning")
            except (json.JSONDecodeError, ValueError):
                # Fallback: regex extraction
                logger.warning(f"Full JSON parse failed, using regex fallback")
                score_value, reasoning = _extract_score_from_text(content)

            return Score(
                value=score_value,
                passed=score_value >= threshold,
                reason=f"LLM judge: {reasoning}",
                evaluator=self.name,
            )

        except Exception as e:
            logger.error(f"LLM judge failed: {e}")
            return Score(value=0.0, passed=False,
                        reason=f"Judge error: {str(e)[:100]}", evaluator=self.name)
