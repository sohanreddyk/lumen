import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlmodel import Session

from analysis.regression import compare_runs, CaseRegression, RegressionReport
from api.database import get_session
from api.services import run_service, result_service, suite_service

router = APIRouter(prefix="/api/suites", tags=["analysis"])


class CaseRegressionOut(BaseModel):
    test_case_id: str
    score_a: float
    score_b: float
    delta: float
    regressed: bool
    passed_a: bool
    passed_b: bool


class RegressionReportOut(BaseModel):
    run_a_id: str
    run_b_id: str
    model_a: str
    model_b: str
    mean_score_a: float
    mean_score_b: float
    score_delta: float
    pass_rate_a: float
    pass_rate_b: float
    pass_rate_delta: float
    regressed: bool
    regression_threshold: float
    p_value: Optional[float]
    effect_size: Optional[float]
    statistically_significant: Optional[bool]
    case_regressions: List[CaseRegressionOut]
    regressed_cases: int
    improved_cases: int
    unchanged_cases: int


@router.get("/{suite_id}/regression", response_model=RegressionReportOut)
def regression_report(
    suite_id: uuid.UUID,
    run_a: uuid.UUID = Query(..., description="Baseline run ID"),
    run_b: uuid.UUID = Query(..., description="Comparison run ID"),
    threshold: float = Query(0.05, description="Score drop threshold to flag regression"),
    session: Session = Depends(get_session),
):
    suite = suite_service.get_suite(session, suite_id)
    if not suite:
        raise HTTPException(status_code=404, detail="Suite not found")

    run_a_obj = run_service.get_run(session, run_a)
    run_b_obj = run_service.get_run(session, run_b)

    if not run_a_obj or run_a_obj.suite_id != suite_id:
        raise HTTPException(status_code=404, detail="run_a not found in this suite")
    if not run_b_obj or run_b_obj.suite_id != suite_id:
        raise HTTPException(status_code=404, detail="run_b not found in this suite")

    if run_a_obj.status != "completed":
        raise HTTPException(status_code=400, detail="run_a is not completed")
    if run_b_obj.status != "completed":
        raise HTTPException(status_code=400, detail="run_b is not completed")

    results_a = [
        {"test_case_id": str(r.test_case_id), "score": r.score, "passed": r.passed}
        for r in result_service.list_results_for_run(session, run_a)
    ]
    results_b = [
        {"test_case_id": str(r.test_case_id), "score": r.score, "passed": r.passed}
        for r in result_service.list_results_for_run(session, run_b)
    ]

    if not results_a or not results_b:
        raise HTTPException(status_code=400, detail="One or both runs have no results")

    report = compare_runs(
        run_a_id=str(run_a),
        run_b_id=str(run_b),
        model_a=run_a_obj.model_name,
        model_b=run_b_obj.model_name,
        pass_rate_a=run_a_obj.pass_rate or 0.0,
        pass_rate_b=run_b_obj.pass_rate or 0.0,
        results_a=results_a,
        results_b=results_b,
        regression_threshold=threshold,
    )

    return RegressionReportOut(
        run_a_id=report.run_a_id,
        run_b_id=report.run_b_id,
        model_a=report.model_a,
        model_b=report.model_b,
        mean_score_a=report.mean_score_a,
        mean_score_b=report.mean_score_b,
        score_delta=report.score_delta,
        pass_rate_a=report.pass_rate_a,
        pass_rate_b=report.pass_rate_b,
        pass_rate_delta=report.pass_rate_delta,
        regressed=report.regressed,
        regression_threshold=report.regression_threshold,
        p_value=report.p_value,
        effect_size=report.effect_size,
        statistically_significant=report.statistically_significant,
        case_regressions=[
            CaseRegressionOut(
                test_case_id=c.test_case_id,
                score_a=c.score_a,
                score_b=c.score_b,
                delta=c.delta,
                regressed=c.regressed,
                passed_a=c.passed_a,
                passed_b=c.passed_b,
            )
            for c in report.case_regressions
        ],
        regressed_cases=report.regressed_cases,
        improved_cases=report.improved_cases,
        unchanged_cases=report.unchanged_cases,
    )


class RunTrend(BaseModel):
    run_id: str
    model_name: str
    created_at: str
    status: str
    avg_score: Optional[float]
    pass_rate: Optional[float]
    total_cases: Optional[int]
    evaluator: Optional[str]


class SuiteTrend(BaseModel):
    suite_id: str
    total_runs: int
    latest_pass_rate: Optional[float]
    best_pass_rate: Optional[float]
    worst_pass_rate: Optional[float]
    trend: str  # improving / degrading / stable / insufficient_data
    runs: List[RunTrend]


@router.get("/{suite_id}/trend", response_model=SuiteTrend)
def suite_trend(
    suite_id: uuid.UUID,
    limit: int = Query(10, description="Number of recent runs to include"),
    session: Session = Depends(get_session),
):
    """Quality trend across recent runs for a suite."""
    suite = suite_service.get_suite(session, suite_id)
    if not suite:
        raise HTTPException(status_code=404, detail="Suite not found")

    runs = run_service.list_runs(session, suite_id=suite_id)
    completed = [r for r in runs if r.status == "completed"][:limit]

    pass_rates = [r.pass_rate for r in completed if r.pass_rate is not None]

    trend = "insufficient_data"
    if len(pass_rates) >= 3:
        # Simple linear trend: compare first half vs second half
        mid = len(pass_rates) // 2
        first_half_avg = sum(pass_rates[:mid]) / mid
        second_half_avg = sum(pass_rates[mid:]) / (len(pass_rates) - mid)
        delta = second_half_avg - first_half_avg
        if delta > 0.05:
            trend = "improving"
        elif delta < -0.05:
            trend = "degrading"
        else:
            trend = "stable"

    return SuiteTrend(
        suite_id=str(suite_id),
        total_runs=len(completed),
        latest_pass_rate=pass_rates[0] if pass_rates else None,
        best_pass_rate=max(pass_rates) if pass_rates else None,
        worst_pass_rate=min(pass_rates) if pass_rates else None,
        trend=trend,
        runs=[
            RunTrend(
                run_id=str(r.id),
                model_name=r.model_name,
                created_at=r.created_at.isoformat(),
                status=r.status,
                avg_score=r.avg_score,
                pass_rate=r.pass_rate,
                total_cases=r.total_cases,
                evaluator=(r.config or {}).get("evaluator"),
            )
            for r in completed
        ],
    )
