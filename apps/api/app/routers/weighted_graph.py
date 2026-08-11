"""
Weighted Graph Algorithms API — Dijkstra (Prim/Kruskal/Floyd-Warshall to
follow, same weighted-adjacency input shape). Separate from
app/routers/graph.py because BFS/DFS trace unweighted frontiers while
these algorithms trace running distances — different visualization needs.

Persistence (Phase 10): saves a lightweight run-history record when the
caller is logged in — see app/core/run_history.py.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user_optional
from app.core.run_history import save_algorithm_run
from app.models.user import User
from app.schemas.weighted_graph import WeightedGraphExecuteRequest, WeightedGraphExecuteResponse
from services.algorithm.graph import dijkstra

router = APIRouter()

WEIGHTED_GRAPH_ALGORITHM_REGISTRY = {
    "dijkstra": dijkstra,
}

MAX_NODES = 10_000  # per docs/Security.md Section 5.2


@router.get("")
def list_weighted_graph_algorithms():
    return {
        "algorithms": [
            {"id": key, "category": "graph-shortest-path"}
            for key in WEIGHTED_GRAPH_ALGORITHM_REGISTRY
        ]
    }


@router.post("/{algorithm_id}/execute", response_model=WeightedGraphExecuteResponse)
def execute_weighted_graph_algorithm(
    algorithm_id: str,
    request: WeightedGraphExecuteRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    algorithm_fn = WEIGHTED_GRAPH_ALGORITHM_REGISTRY.get(algorithm_id)
    if algorithm_fn is None:
        raise HTTPException(
            status_code=404,
            detail={"error": {"code": "ALGORITHM_NOT_FOUND", "message": f"Unknown algorithm '{algorithm_id}'"}},
        )

    adjacency = {
        int(k): [(pair[0], pair[1]) for pair in v]
        for k, v in request.input.adjacency.items()
    }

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

    # Negative-weight guard (docs/Rules.md Section 8 — Dijkstra assumes non-negative weights)
    for neighbors in adjacency.values():
        for _, weight in neighbors:
            if weight < 0:
                raise HTTPException(
                    status_code=422,
                    detail={
                        "error": {
                            "code": "INVALID_INPUT_SHAPE",
                            "message": "Dijkstra does not support negative edge weights. Use Floyd-Warshall/Bellman-Ford instead.",
                        }
                    },
                )

    result = algorithm_fn(adjacency, request.input.start)
    result_dict = result.to_dict()

    result_dict["saved"] = save_algorithm_run(
        db, current_user,
        algorithm_id=algorithm_id,
        category="graph-shortest-path",
        input_size=len(adjacency),
        step_count=len(result_dict["trace"]),
        execution_time_ms=result_dict["execution_time_ms"],
    )
    return result_dict
