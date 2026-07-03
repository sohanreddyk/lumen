"""
LLM-as-Judge evaluator.

Sends the input prompt, expected output, actual output, and rubric to
a configured LLM endpoint. The LLM returns a structured JSON score.

The judge prompt is carefully designed to return ONLY valid JSON:
{
  "score": 0.85,
  "reasoning": "The answer correctly identifies Paris as the capital..."
}

Design decisions:
- Uses the same OpenAI-compatible endpoint as the eval run itself
- Temperature=0 for deterministic scoring
- Falls back to score=0.0 if JSON parsing fails
- Rubric is optional; defaults to "Does the actual output correctly answer the prompt?"
"""

import json
import logging

import httpx

from evaluators.base import BaseEvaluator, Score

logger = logging.getLogger("lumen.evaluator.llm_judge")

JUDGE_SYSTEM_PROMPT = """You are an expert evaluator for AI systems. 
Your job is to score an AI response against an expected answer and rubric.

You MUST respond with ONLY valid JSON in this exact format — no other text:
{
  "score": <float between 0.0 and 1.0>,
  "reasoning": "<one sentence explanation>"
}

Scoring guide:
- 1.0 = Perfect answer, fully correct and complete
- 0.8 = Mostly correct with minor issues
- 0.6 = Partially correct, key information present but incomplete
- 0.4 = Some relevant content but significant errors or omissions  
- 0.2 = Mostly incorrect but shows minimal understanding
- 0.0 = Completely wrong or irrelevant
"""

JUDGE_USER_TEMPLATE = """Evaluate this AI response:

QUESTION: {input_prompt}

EXPECTED ANSWER: {expected_output}

ACTUAL RESPONSE: {actual_output}

RUBRIC: {rubric}

Respond with ONLY the JSON score object."""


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
        rubric = config.get("rubric") or "Does the actual output correctly and completely answer the question?"
        timeout = config.get("judge_timeout", 60)

        if not actual_output or not actual_output.strip():
            return Score(
                value=0.0,
                passed=False,
                reason="Actual output is empty",
                evaluator=self.name,
            )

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

            # Parse JSON — strip markdown fences if present
            content = content.strip()
            if content.startswith("```"):
                lines = content.split("\n")
                content = "\n".join(
                    l for l in lines
                    if not l.startswith("```")
                ).strip()

            result = json.loads(content)
            score_value = float(result.get("score", 0.0))
            score_value = max(0.0, min(1.0, score_value))
            reasoning = result.get("reasoning", "No reasoning provided")

            return Score(
                value=score_value,
                passed=score_value >= threshold,
                reason=f"LLM judge: {reasoning}",
                evaluator=self.name,
            )

        except json.JSONDecodeError as e:
            logger.warning(f"LLM judge returned invalid JSON: {e}. Content: {content[:200]}")
            return Score(
                value=0.0,
                passed=False,
                reason=f"Judge returned invalid JSON: {str(e)[:100]}",
                evaluator=self.name,
            )
        except Exception as e:
            logger.error(f"LLM judge failed: {e}")
            return Score(
                value=0.0,
                passed=False,
                reason=f"Judge error: {str(e)[:100]}",
                evaluator=self.name,
            )
