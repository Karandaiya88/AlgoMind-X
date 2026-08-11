"""
Minimum Spanning Tree Algorithms API — Prim's and Kruskal's.

Both share the weighted-adjacency input shape (docs/Schemas: mst.py) but
Prim requires a `start` node while Kruskal ignores it — validated per
algorithm below rather than forcing a one-size-fits-all required field.

Security note (docs/Security.md Section 5): fixed-registry principle,
same as other algorithm routers.

Persistence (Phase 10): saves a lightweight run-history record when the
caller is logged in — see app/core/run_history.py.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user_optional
from app.core.run_history import save_algorithm_run
from app.models.user import User
from app.schemas.mst import MSTExecuteRequest, MSTExecuteResponse
from services.algorithm.graph import kruskal, prim

router = APIRouter()

MAX_NODES = 10_000  # per docs/Security.md Section 5.2


@router.get("")
def list_mst_algorithms():
    return {
        "algorithms": [
            {"id": "prim", "category": "graph-mst", "requires_start": True},
            {"id": "kruskal", "category": "graph-mst", "requires_start": False},
        ]
    }


@router.post("/{algorithm_id}/execute", response_model=MSTExecuteResponse)
def execute_mst_algorithm(
    algorithm_id: str,
    request: MSTExecuteRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    if algorithm_id not in ("prim", "kruskal"):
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

    if algorithm_id == "prim":
        if request.input.start is None or request.input.start not in adjacency:
            raise HTTPException(
                status_code=422,
                detail={"error": {"code": "INVALID_INPUT_SHAPE", "message": "Prim's algorithm requires a valid 'start' node present in the graph"}},
            )
        result = prim(adjacency, request.input.start)
    else:
        result = kruskal(adjacency)

    result_dict = result.to_dict()
    result_dict["saved"] = save_algorithm_run(
        db, current_user,
        algorithm_id=algorithm_id,
        category="graph-mst",
        input_size=len(adjacency),
        step_count=len(result_dict["trace"]),
        execution_time_ms=result_dict["execution_time_ms"],
    )
    return result_dict
