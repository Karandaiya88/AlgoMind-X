"""
Benchmark API — docs/API-spec.md Section 4.

v1 is synchronous (small/medium inputs return immediately with
status="completed"); the async job-queue version (status="queued" ->
"running" -> "completed", per the original API-spec.md draft) is a
post-v1 upgrade once input sizes/concurrent load require it
(docs/Phases.md, docs/Rules.md Section 8 — avoid premature complexity).

Persistence (added Phase 10): if the caller is logged in (valid Bearer
token), the run is saved to `benchmark_runs` and shows up in
GET /benchmark/history. Anonymous calls work exactly as before — nothing
is saved, `saved: false` in the response. Auth is optional here, not
required, since forcing login to try the benchmark tool would be a
worse product decision than the history feature is worth.

Security note (docs/Security.md Section 5): algorithm_ids are validated
against the fixed SORTING_ALGORITHM_REGISTRY — no arbitrary code path.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user_optional
from app.models.benchmark_run import BenchmarkRun
from app.models.user import User
from app.schemas.benchmark import (
    BenchmarkHistoryEntry,
    BenchmarkHistoryResponse,
    BenchmarkRunRequest,
    BenchmarkRunResponse,
)
from services.benchmark.engine import SORTING_ALGORITHM_REGISTRY, run_benchmark

router = APIRouter()

MAX_INPUT_SIZE = 200_000  # smaller than the single-algorithm cap — running
# N algorithms concurrently multiplies the resource cost of a large input.
MIN_ALGORITHMS = 2  # a "benchmark" implies comparison; single-algorithm
# timing belongs to the regular /algorithms/{id}/execute endpoint.


@router.post("/run", response_model=BenchmarkRunResponse)
def run_benchmark_endpoint(
    request: BenchmarkRunRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    unknown = [a for a in request.algorithm_ids if a not in SORTING_ALGORITHM_REGISTRY]
    if unknown:
        raise HTTPException(
            status_code=404,
            detail={"error": {"code": "ALGORITHM_NOT_FOUND", "message": f"Unknown algorithm(s): {unknown}"}},
        )

    if len(request.algorithm_ids) < MIN_ALGORITHMS:
        raise HTTPException(
            status_code=422,
            detail={
                "error": {
                    "code": "INVALID_INPUT_SHAPE",
                    "message": f"A benchmark requires at least {MIN_ALGORITHMS} algorithm_ids to compare",
                }
            },
        )

    if len(request.dataset.values) > MAX_INPUT_SIZE:
        raise HTTPException(
            status_code=422,
            detail={"error": {"code": "INVALID_INPUT_SHAPE", "message": f"Dataset exceeds max size of {MAX_INPUT_SIZE}"}},
        )

    result = run_benchmark(request.algorithm_ids, request.dataset.values)
    result_dict = result.to_dict()

    saved = False
    if current_user is not None:
        run_record = BenchmarkRun(
            user_id=current_user.id,
            input_size=result_dict["input_size"],
            algorithm_ids=request.algorithm_ids,
            results=result_dict["results"],
        )
        db.add(run_record)
        db.commit()
        saved = True

    result_dict["saved"] = saved
    return result_dict


@router.get("/history", response_model=BenchmarkHistoryResponse)
def get_benchmark_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_optional),
):
    if current_user is None:
        raise HTTPException(
            status_code=401,
            detail={"error": {"code": "INVALID_CREDENTIALS", "message": "Sign in to view your benchmark history"}},
        )

    runs = (
        db.query(BenchmarkRun)
        .filter(BenchmarkRun.user_id == current_user.id)
        .order_by(BenchmarkRun.created_at.desc())
        .limit(50)
        .all()
    )

    return BenchmarkHistoryResponse(
        runs=[
            BenchmarkHistoryEntry(
                id=str(r.id),
                input_size=r.input_size,
                algorithm_ids=r.algorithm_ids,
                results=r.results,
                created_at=r.created_at.isoformat(),
            )
            for r in runs
        ]
    )
