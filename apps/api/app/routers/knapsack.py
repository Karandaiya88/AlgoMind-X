"""
Knapsack API — 0/1 Knapsack DP algorithm.

Security note (docs/Security.md Section 5): weights/values/capacity are
data (validated by Pydantic types + the size guard below), never code.

Persistence (Phase 10): saves a lightweight run-history record when the
caller is logged in — see app/core/run_history.py.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user_optional
from app.core.run_history import save_algorithm_run
from app.models.user import User
from app.schemas.knapsack import KnapsackExecuteRequest, KnapsackExecuteResponse
from services.algorithm.knapsack import knapsack_01

router = APIRouter()

MAX_ITEMS = 500
MAX_CAPACITY = 10_000  # DP table is items x capacity — bound both dimensions


@router.post("/execute", response_model=KnapsackExecuteResponse)
def execute_knapsack(
    request: KnapsackExecuteRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    weights = request.input.weights
    values = request.input.values
    capacity = request.input.capacity

    if len(weights) != len(values):
        raise HTTPException(
            status_code=422,
            detail={"error": {"code": "INVALID_INPUT_SHAPE", "message": "weights and values must be the same length"}},
        )

    if len(weights) > MAX_ITEMS:
        raise HTTPException(
            status_code=422,
            detail={"error": {"code": "INVALID_INPUT_SHAPE", "message": f"Number of items exceeds max of {MAX_ITEMS}"}},
        )

    if capacity < 0 or capacity > MAX_CAPACITY:
        raise HTTPException(
            status_code=422,
            detail={"error": {"code": "INVALID_INPUT_SHAPE", "message": f"Capacity must be between 0 and {MAX_CAPACITY}"}},
        )

    if any(w < 0 for w in weights) or any(v < 0 for v in values):
        raise HTTPException(
            status_code=422,
            detail={"error": {"code": "INVALID_INPUT_SHAPE", "message": "weights and values must be non-negative"}},
        )

    result = knapsack_01(weights, values, capacity)
    result_dict = result.to_dict()

    result_dict["saved"] = save_algorithm_run(
        db, current_user,
        algorithm_id="knapsack",
        category="dynamic-programming",
        input_size=len(weights),
        step_count=len(result_dict["trace"]),
        execution_time_ms=result_dict["execution_time_ms"],
    )
    return result_dict
