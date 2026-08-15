"""
Dashboard API — aggregate stats over a logged-in user's run history
(docs/PRD.md Section 8.1, Section 8.5 Analytics). Reads from both
`algorithm_runs` and `benchmark_runs` (Phase 10's persistence layer) —
no new tables, this is a read/aggregation layer on top of what's already
being saved.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user_optional
from app.models.algorithm_run import AlgorithmRun
from app.models.benchmark_run import BenchmarkRun
from app.models.user import User
from app.schemas.dashboard import CategoryBreakdown, DashboardSummary, RecentActivityEntry

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    if current_user is None:
        raise HTTPException(
            status_code=401,
            detail={"error": {"code": "INVALID_CREDENTIALS", "message": "Sign in to view your dashboard"}},
        )

    total_algorithm_runs = (
        db.query(func.count(AlgorithmRun.id)).filter(AlgorithmRun.user_id == current_user.id).scalar() or 0
    )
    total_benchmark_runs = (
        db.query(func.count(BenchmarkRun.id)).filter(BenchmarkRun.user_id == current_user.id).scalar() or 0
    )

    most_used_row = (
        db.query(AlgorithmRun.algorithm_id, func.count(AlgorithmRun.id).label("cnt"))
        .filter(AlgorithmRun.user_id == current_user.id)
        .group_by(AlgorithmRun.algorithm_id)
        .order_by(func.count(AlgorithmRun.id).desc())
        .first()
    )
    most_used_algorithm = most_used_row[0] if most_used_row else None

    avg_time = (
        db.query(func.avg(AlgorithmRun.execution_time_ms))
        .filter(AlgorithmRun.user_id == current_user.id)
        .scalar()
    )

    category_rows = (
        db.query(AlgorithmRun.category, func.count(AlgorithmRun.id).label("cnt"))
        .filter(AlgorithmRun.user_id == current_user.id)
        .group_by(AlgorithmRun.category)
        .order_by(func.count(AlgorithmRun.id).desc())
        .all()
    )

    # Merge the two most-recent lists (already-persisted data, small N —
    # no need for a UNION query) and take the newest 10 overall.
    recent_runs = (
        db.query(AlgorithmRun)
        .filter(AlgorithmRun.user_id == current_user.id)
        .order_by(AlgorithmRun.created_at.desc())
        .limit(10)
        .all()
    )
    recent_benchmarks = (
        db.query(BenchmarkRun)
        .filter(BenchmarkRun.user_id == current_user.id)
        .order_by(BenchmarkRun.created_at.desc())
        .limit(10)
        .all()
    )

    activity: list[RecentActivityEntry] = [
        RecentActivityEntry(type="algorithm_run", label=r.algorithm_id, created_at=r.created_at.isoformat())
        for r in recent_runs
    ] + [
        RecentActivityEntry(
            type="benchmark_run",
            label=" vs ".join(b.algorithm_ids),
            created_at=b.created_at.isoformat(),
        )
        for b in recent_benchmarks
    ]
    activity.sort(key=lambda a: a.created_at, reverse=True)

    return DashboardSummary(
        total_algorithm_runs=total_algorithm_runs,
        total_benchmark_runs=total_benchmark_runs,
        most_used_algorithm=most_used_algorithm,
        avg_execution_time_ms=round(avg_time, 4) if avg_time is not None else None,
        category_breakdown=[CategoryBreakdown(category=c, count=n) for c, n in category_rows],
        recent_activity=activity[:10],
    )
