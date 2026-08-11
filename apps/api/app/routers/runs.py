"""
Runs API — history for single-algorithm executions (Quick Sort, BFS/DFS,
Dijkstra, Prim/Kruskal, Knapsack, Floyd-Warshall, N-Queens). Separate from
/benchmark/history (docs/routers/benchmark.py), which covers multi-
algorithm comparison runs specifically.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user_optional
from app.models.algorithm_run import AlgorithmRun
from app.models.user import User
from app.schemas.runs import AlgorithmRunHistoryEntry, AlgorithmRunHistoryResponse

router = APIRouter()


@router.get("/history", response_model=AlgorithmRunHistoryResponse)
def get_algorithm_run_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_optional),
):
    if current_user is None:
        raise HTTPException(
            status_code=401,
            detail={"error": {"code": "INVALID_CREDENTIALS", "message": "Sign in to view your run history"}},
        )

    runs = (
        db.query(AlgorithmRun)
        .filter(AlgorithmRun.user_id == current_user.id)
        .order_by(AlgorithmRun.created_at.desc())
        .limit(100)
        .all()
    )

    return AlgorithmRunHistoryResponse(
        runs=[
            AlgorithmRunHistoryEntry(
                id=str(r.id),
                algorithm_id=r.algorithm_id,
                category=r.category,
                input_size=r.input_size,
                step_count=r.step_count,
                execution_time_ms=round(r.execution_time_ms, 4),
                created_at=r.created_at.isoformat(),
            )
            for r in runs
        ]
    )
