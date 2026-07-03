from evaluators.base import BaseEvaluator, Score


class KeywordEvaluator(BaseEvaluator):
    name = "keyword"

    def evaluate(self, input_prompt, expected_output, actual_output, config):
        threshold = config.get("pass_threshold", 0.5)
        keywords = config.get("keywords") or (
            [expected_output.strip()] if expected_output else []
        )
        actual_lower = (actual_output or "").lower()

        if not keywords:
            return Score(
                value=0.0,
                passed=False,
                reason="No keywords configured",
                evaluator=self.name,
            )

        matched = [kw for kw in keywords if kw.lower() in actual_lower]
        score = len(matched) / len(keywords)
        reason = (
            f"Matched {len(matched)}/{len(keywords)} keywords: {matched}"
        )
        return Score(
            value=score,
            passed=score >= threshold,
            reason=reason,
            evaluator=self.name,
        )
