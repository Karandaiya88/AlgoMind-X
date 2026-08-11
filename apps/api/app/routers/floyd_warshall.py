"""
Floyd-Warshall API — All-Pairs Shortest Path.

Security note (docs/Security.md Section 5): O(n^3) complexity means the
node-count guard here is tighter than BFS/DFS/Dijkstra's — a large graph
would be a real resource-exhaustion vector, not just a slow response.

Persistence (Phase 10): saves a lightweight run-history record when the
caller is logged in — see app/core/run_history.py.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user_optional
from app.core.run_history import save_algorithm_run
from app.models.user import User
from app.schemas.floyd_warshall import FloydWarshallExecuteRequest, FloydWarshallExecuteResponse
from services.algorithm.floyd_warshall import floyd_warshall

router = APIRouter()

MAX_NODES = 150  # O(n^3) — keep this well below the graph-traversal cap


@router.post("/execute", response_model=FloydWarshallExecuteResponse)
def execute_floyd_warshall(
    request: FloydWarshallExecuteRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    adjacency = {
        int(k): [(pair[0], pair[1]) for pair in v]
        for k, v in request.input.adjacency.items()
    }

    if len(adjacency) > MAX_NODES:
        raise HTTPException(
            status_code=422,
            detail={
                "error": {
                    "code": "INVALID_INPUT_SHAPE",
                    "message": f"Floyd-Warshall is O(n^3) — graph exceeds max node count of {MAX_NODES}",
                }
            },
        )

    result = floyd_warshall(adjacency)
    result_dict = result.to_dict()

    result_dict["saved"] = save_algorithm_run(
        db, current_user,
        algorithm_id="floyd-warshall",
        category="graph-shortest-path",
        input_size=len(adjacency),
        step_count=len(result_dict["trace"]),
        execution_time_ms=result_dict["execution_time_ms"],
    )
    return result_dict
