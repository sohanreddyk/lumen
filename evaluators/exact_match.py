from evaluators.base import BaseEvaluator, Score


class ExactMatchEvaluator(BaseEvaluator):
    name = "exact_match"

    def evaluate(self, input_prompt, expected_output, actual_output, config):
        threshold = config.get("pass_threshold", 0.5)
        # Normalize: strip whitespace, case-insensitive
        expected = (expected_output or "").strip().lower()
        actual = (actual_output or "").strip().lower()

        if expected in actual or actual == expected:
            score = 1.0
            reason = "Exact match found"
        else:
            score = 0.0
            reason = f"Expected '{expected_output}' not found in actual output"

        return Score(
            value=score,
            passed=score >= threshold,
            reason=reason,
            evaluator=self.name,
        )
