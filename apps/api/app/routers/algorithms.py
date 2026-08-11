"""
Algorithms API — see docs/API-spec.md Section 3.

Security note (docs/Security.md Section 5): this router ONLY ever
dispatches to a fixed, pre-implemented registry of algorithm functions.
There is no dynamic/eval-based execution path — user input is always
data, never code.

Persistence (Phase 10): saves a lightweight run-history record when the
caller is logged in — see app/core/run_history.py.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user_optional
from app.core.run_history import save_algorithm_run
from app.models.user import User
from app.schemas.algorithms import ExecuteRequest, ExecuteResponse
from services.algorithm.sorting import merge_sort, quick_sort
from services.algorithm.stack import stack_ops

router = APIRouter()

# Fixed registry — the only algorithms this endpoint will ever execute.
# Adding a new algorithm means adding it here explicitly, never dynamically.
ALGORITHM_REGISTRY = {
    "quick-sort": quick_sort,
    "merge-sort": merge_sort,
    "stack": stack_ops,
}

MAX_ARRAY_SIZE = 1_000_000  # per docs/Security.md Section 5.2

ALGORITHM_CATEGORIES = {
    "quick-sort": "sorting",
    "merge-sort": "sorting",
    "stack": "data-structure",
}


@router.get("")
def list_algorithms():
    return {
        "algorithms": [
            {"id": key, "category": ALGORITHM_CATEGORIES.get(key, "uncategorized")}
            for key in ALGORITHM_REGISTRY
        ]
    }


@router.post("/{algorithm_id}/execute", response_model=ExecuteResponse)
def execute_algorithm(
    algorithm_id: str,
    request: ExecuteRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    algorithm_fn = ALGORITHM_REGISTRY.get(algorithm_id)
    if algorithm_fn is None:
        raise HTTPException(
            status_code=404,
            detail={"error": {"code": "ALGORITHM_NOT_FOUND", "message": f"Unknown algorithm '{algorithm_id}'"}},
        )

    if len(request.input.values) > MAX_ARRAY_SIZE:
        raise HTTPException(
            status_code=422,
            detail={
                "error": {
                    "code": "INVALID_INPUT_SHAPE",
                    "message": f"Input exceeds max array size of {MAX_ARRAY_SIZE}",
                }
            },
        )

    result = algorithm_fn(request.input.values)
    result_dict = result.to_dict()

    result_dict["saved"] = save_algorithm_run(
        db, current_user,
        algorithm_id=algorithm_id,
        category=ALGORITHM_CATEGORIES.get(algorithm_id, "uncategorized"),
        input_size=len(request.input.values),
        step_count=len(result_dict["trace"]),
        execution_time_ms=result_dict["execution_time_ms"],
    )
    return result_dict
