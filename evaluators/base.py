from dataclasses import dataclass


@dataclass
class Score:
    value: float      # 0.0 – 1.0
    passed: bool
    reason: str
    evaluator: str


class BaseEvaluator:
    name: str = "base"

    def evaluate(
        self,
        input_prompt: str,
        expected_output: str,
        actual_output: str,
        config: dict,
    ) -> Score:
        raise NotImplementedError
