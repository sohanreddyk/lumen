from evaluators.base import BaseEvaluator, Score
from evaluators.exact_match import ExactMatchEvaluator
from evaluators.keyword import KeywordEvaluator
from evaluators.regex_eval import RegexEvaluator
from evaluators.embedding_similarity import EmbeddingSimilarityEvaluator
from evaluators.llm_judge import LLMJudgeEvaluator

EVALUATOR_REGISTRY: dict[str, BaseEvaluator] = {
    "exact_match":          ExactMatchEvaluator(),
    "keyword":              KeywordEvaluator(),
    "regex":                RegexEvaluator(),
    "embedding_similarity": EmbeddingSimilarityEvaluator(),
    "llm_judge":            LLMJudgeEvaluator(),
}


def get_evaluator(name: str) -> BaseEvaluator:
    ev = EVALUATOR_REGISTRY.get(name)
    if not ev:
        raise ValueError(
            f"Unknown evaluator '{name}'. "
            f"Available: {list(EVALUATOR_REGISTRY)}"
        )
    return ev


__all__ = ["get_evaluator", "Score", "EVALUATOR_REGISTRY"]
