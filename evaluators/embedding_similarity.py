"""
Embedding similarity evaluator using sentence-transformers.

Uses all-MiniLM-L6-v2 (80MB, CPU-friendly) to embed both the expected
and actual output, then computes cosine similarity.

Forced to CPU to avoid MPS/fork conflicts on macOS with Celery.
"""

import logging
import os

import numpy as np

from evaluators.base import BaseEvaluator, Score

logger = logging.getLogger("lumen.evaluator.embedding")

# Force CPU — avoids SIGABRT when PyTorch MPS is used inside forked workers
os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")

_model = None
MODEL_NAME = "all-MiniLM-L6-v2"


def _get_model():
    global _model
    if _model is None:
        logger.info(f"Loading embedding model: {MODEL_NAME} (CPU)")
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(MODEL_NAME, device="cpu")
        logger.info("Embedding model loaded.")
    return _model


def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


class EmbeddingSimilarityEvaluator(BaseEvaluator):
    name = "embedding_similarity"

    def evaluate(
        self,
        input_prompt: str,
        expected_output: str,
        actual_output: str,
        config: dict,
    ) -> Score:
        threshold = config.get("pass_threshold", 0.7)

        if not expected_output or not expected_output.strip():
            return Score(
                value=0.0,
                passed=False,
                reason="No expected output to compare against",
                evaluator=self.name,
            )

        if not actual_output or not actual_output.strip():
            return Score(
                value=0.0,
                passed=False,
                reason="Actual output is empty",
                evaluator=self.name,
            )

        try:
            model = _get_model()
            embeddings = model.encode(
                [expected_output.strip(), actual_output.strip()],
                convert_to_numpy=True,
                show_progress_bar=False,
            )
            similarity = _cosine_similarity(embeddings[0], embeddings[1])
            similarity = max(0.0, min(1.0, similarity))

            passed = similarity >= threshold
            reason = (
                f"Cosine similarity: {similarity:.3f} "
                f"({'≥' if passed else '<'} threshold {threshold})"
            )

            return Score(
                value=similarity,
                passed=passed,
                reason=reason,
                evaluator=self.name,
            )

        except Exception as e:
            logger.error(f"Embedding similarity failed: {e}")
            return Score(
                value=0.0,
                passed=False,
                reason=f"Embedding error: {e}",
                evaluator=self.name,
            )
