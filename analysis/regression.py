"""
Regression detection between two eval runs on the same suite.

Simple comparison (always available):
  - Compare mean scores of run_a vs run_b
  - Flag if score dropped > threshold (default 5%)
  - Per-test-case regression breakdown

Statistical comparison (when both runs have >= 5 results):
  - Mann-Whitney U test on score distributions
  - Returns p-value and effect size (rank-biserial correlation)
  - Significant if p < 0.05 and effect_size > 0.2
"""

from dataclasses import dataclass, field
from typing import List, Optional

try:
    from scipy import stats as scipy_stats
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False


@dataclass
class CaseRegression:
    test_case_id: str
    score_a: float
    score_b: float
    delta: float          # score_b - score_a (negative = regressed)
    regressed: bool
    passed_a: bool
    passed_b: bool


@dataclass
class RegressionReport:
    run_a_id: str
    run_b_id: str
    model_a: str
    model_b: str

    mean_score_a: float
    mean_score_b: float
    score_delta: float        # mean_b - mean_a
    pass_rate_a: float
    pass_rate_b: float
    pass_rate_delta: float

    regressed: bool           # True if quality dropped meaningfully
    regression_threshold: float

    # Statistical test results (None if insufficient data)
    p_value: Optional[float] = None
    effect_size: Optional[float] = None
    statistically_significant: Optional[bool] = None

    # Per-case breakdown
    case_regressions: List[CaseRegression] = field(default_factory=list)
    regressed_cases: int = 0
    improved_cases: int = 0
    unchanged_cases: int = 0


def compare_runs(
    run_a_id: str,
    run_b_id: str,
    model_a: str,
    model_b: str,
    pass_rate_a: float,
    pass_rate_b: float,
    results_a: List[dict],   # [{"test_case_id": str, "score": float, "passed": bool}]
    results_b: List[dict],
    regression_threshold: float = 0.05,
) -> RegressionReport:
    """
    Compare two runs. results_a and results_b are lists of result dicts.
    We align by test_case_id so only shared test cases are compared.
    """
    # Index by test_case_id
    index_a = {r["test_case_id"]: r for r in results_a}
    index_b = {r["test_case_id"]: r for r in results_b}
    shared_ids = set(index_a.keys()) & set(index_b.keys())

    scores_a = [index_a[tc]["score"] for tc in shared_ids]
    scores_b = [index_b[tc]["score"] for tc in shared_ids]

    mean_a = sum(scores_a) / len(scores_a) if scores_a else 0.0
    mean_b = sum(scores_b) / len(scores_b) if scores_b else 0.0
    score_delta = mean_b - mean_a
    pass_rate_delta = pass_rate_b - pass_rate_a

    # Simple regression flag: score dropped more than threshold
    regressed = score_delta < -regression_threshold

    # Per-case breakdown
    case_regressions = []
    regressed_count = 0
    improved_count = 0
    unchanged_count = 0

    for tc_id in shared_ids:
        sa = index_a[tc_id]["score"]
        sb = index_b[tc_id]["score"]
        delta = sb - sa
        case_reg = delta < -regression_threshold
        case_imp = delta > regression_threshold

        case_regressions.append(CaseRegression(
            test_case_id=tc_id,
            score_a=sa,
            score_b=sb,
            delta=delta,
            regressed=case_reg,
            passed_a=index_a[tc_id]["passed"],
            passed_b=index_b[tc_id]["passed"],
        ))

        if case_reg:
            regressed_count += 1
        elif case_imp:
            improved_count += 1
        else:
            unchanged_count += 1

    # Sort: most regressed first
    case_regressions.sort(key=lambda c: c.delta)

    # Statistical test (Mann-Whitney U) if enough data
    p_value = None
    effect_size = None
    statistically_significant = None

    if SCIPY_AVAILABLE and len(scores_a) >= 5 and len(scores_b) >= 5:
        try:
            result = scipy_stats.mannwhitneyu(
                scores_a, scores_b, alternative="greater"
            )
            p_value = float(result.pvalue)
            n = len(scores_a) * len(scores_b)
            # Rank-biserial correlation as effect size
            effect_size = float(1 - (2 * result.statistic) / n)
            statistically_significant = p_value < 0.05 and abs(effect_size) > 0.2
        except Exception:
            pass

    return RegressionReport(
        run_a_id=run_a_id,
        run_b_id=run_b_id,
        model_a=model_a,
        model_b=model_b,
        mean_score_a=mean_a,
        mean_score_b=mean_b,
        score_delta=score_delta,
        pass_rate_a=pass_rate_a,
        pass_rate_b=pass_rate_b,
        pass_rate_delta=pass_rate_delta,
        regressed=regressed,
        regression_threshold=regression_threshold,
        p_value=p_value,
        effect_size=effect_size,
        statistically_significant=statistically_significant,
        case_regressions=case_regressions,
        regressed_cases=regressed_count,
        improved_cases=improved_count,
        unchanged_cases=unchanged_count,
    )
