"""
N-Queens API — Backtracking.

Security note (docs/Security.md Section 5): find_all=True enumerates every
solution, which grows fast (N=8 has 92 solutions). MAX_N_FIND_ALL is
tighter than MAX_N for the single-solution case to keep response size and
compute time bounded.
"""

from fastapi import APIRouter, HTTPException

from app.schemas.n_queens import NQueensExecuteRequest, NQueensExecuteResponse
from services.algorithm.n_queens import n_queens

router = APIRouter()

MAX_N = 12
MAX_N_FIND_ALL = 9


@router.post("/execute", response_model=NQueensExecuteResponse)
def execute_n_queens(request: NQueensExecuteRequest):
    n = request.input.n
    find_all = request.input.find_all

    if n < 0:
        raise HTTPException(
            status_code=422,
            detail={"error": {"code": "INVALID_INPUT_SHAPE", "message": "n must be non-negative"}},
        )

    limit = MAX_N_FIND_ALL if find_all else MAX_N
    if n > limit:
        raise HTTPException(
            status_code=422,
            detail={
                "error": {
                    "code": "INVALID_INPUT_SHAPE",
                    "message": f"n exceeds max of {limit} for find_all={find_all}",
                }
            },
        )

    result = n_queens(n, find_all=find_all)
    return result.to_dict()
