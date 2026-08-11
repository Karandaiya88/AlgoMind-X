"""
Graph Algorithms API — BFS/DFS (extends docs/API-spec.md Section 3 pattern
to graph-shaped input). Documented separately here since the request/trace
shape differs from array-based algorithms; docs/API-spec.md will be updated
to include this endpoint group as graph algorithms are finalized.

Security note (docs/Security.md Section 5): same fixed-registry, no dynamic
execution principle as apps/api/app/routers/algorithms.py.

Persistence (Phase 10): saves a lightweight run-history record when the
caller is logged in — see app/core/run_history.py.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user_optional
from app.core.run_history import save_algorithm_run
from app.models.user import User
from app.schemas.graph import GraphExecuteRequest, GraphExecuteResponse
from services.algorithm.graph import bfs, dfs

router = APIRouter()

GRAPH_ALGORITHM_REGISTRY = {
    "bfs": bfs,
    "dfs": dfs,
}

MAX_NODES = 10_000  # per docs/Security.md Section 5.2 sizing principle


@router.get("")
def list_graph_algorithms():
    return {"algorithms": [{"id": key, "category": "graph-traversal"} for key in GRAPH_ALGORITHM_REGISTRY]}


@router.post("/{algorithm_id}/execute", response_model=GraphExecuteResponse)
def execute_graph_algorithm(
    algorithm_id: str,
    request: GraphExecuteRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    algorithm_fn = GRAPH_ALGORITHM_REGISTRY.get(algorithm_id)
    if algorithm_fn is None:
        raise HTTPException(
            status_code=404,
            detail={"error": {"code": "ALGORITHM_NOT_FOUND", "message": f"Unknown algorithm '{algorithm_id}'"}},
        )

    adjacency = {int(k): v for k, v in request.input.adjacency.items()}

    if len(adjacency) > MAX_NODES:
        raise HTTPException(
            status_code=422,
            detail={"error": {"code": "INVALID_INPUT_SHAPE", "message": f"Graph exceeds max node count of {MAX_NODES}"}},
        )

    if request.input.start not in adjacency:
        raise HTTPException(
            status_code=422,
            detail={"error": {"code": "INVALID_INPUT_SHAPE", "message": f"Start node {request.input.start} not found in graph"}},
        )

    result = algorithm_fn(adjacency, request.input.start)
    result_dict = result.to_dict()

    result_dict["saved"] = save_algorithm_run(
        db, current_user,
        algorithm_id=algorithm_id,
        category="graph-traversal",
        input_size=len(adjacency),
        step_count=len(result_dict["trace"]),
        execution_time_ms=result_dict["execution_time_ms"],
    )
    return result_dict
