"""
Algorithms API — see docs/API-spec.md Section 3.

Security note (docs/Security.md Section 5): this router ONLY ever
dispatches to a fixed, pre-implemented registry of algorithm functions.
There is no dynamic/eval-based execution path — user input is always
data, never code.
"""

from fastapi import APIRouter, HTTPException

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
def execute_algorithm(algorithm_id: str, request: ExecuteRequest):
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
    return result.to_dict()
