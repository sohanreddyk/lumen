import re

from evaluators.base import BaseEvaluator, Score


class RegexEvaluator(BaseEvaluator):
    name = "regex"

    def evaluate(self, input_prompt, expected_output, actual_output, config):
        threshold = config.get("pass_threshold", 0.5)
        pattern = config.get("pattern") or re.escape(expected_output or "")

        if not pattern:
            return Score(
                value=0.0,
                passed=False,
                reason="No regex pattern configured",
                evaluator=self.name,
            )

        try:
            match = re.search(pattern, actual_output or "", re.IGNORECASE)
            if match:
                return Score(
                    value=1.0,
                    passed=True,
                    reason=f"Pattern '{pattern}' matched at position {match.start()}",
                    evaluator=self.name,
                )
            return Score(
                value=0.0,
                passed=False,
                reason=f"Pattern '{pattern}' not found in output",
                evaluator=self.name,
            )
        except re.error as e:
            return Score(
                value=0.0,
                passed=False,
                reason=f"Invalid regex pattern: {e}",
                evaluator=self.name,
            )
