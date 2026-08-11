"""
save_algorithm_run — shared helper called from every algorithm router
(algorithms.py, graph.py, weighted_graph.py, mst.py, knapsack.py,
floyd_warshall.py, n_queens.py) so the "save history if logged in" logic
lives in one place instead of being copy-pasted seven times.
"""

from sqlalchemy.orm import Session

from app.models.algorithm_run import AlgorithmRun
from app.models.user import User


def save_algorithm_run(
    db: Session,
    current_user: User | None,
    algorithm_id: str,
    category: str,
    input_size: int,
    step_count: int,
    execution_time_ms: float,
) -> bool:
    """Returns True if a run record was saved (user was logged in)."""
    if current_user is None:
        return False

    run = AlgorithmRun(
        user_id=current_user.id,
        algorithm_id=algorithm_id,
        category=category,
        input_size=input_size,
        step_count=step_count,
        execution_time_ms=execution_time_ms,
    )
    db.add(run)
    db.commit()
    return True
