"""
Benchmark API — docs/API-spec.md Section 4.

v1 is synchronous (small/medium inputs return immediately with
status="completed"); the async job-queue version (status="queued" ->
"running" -> "completed", per the original API-spec.md draft) is a
post-v1 upgrade once input sizes/concurrent load require it
(docs/Phases.md, docs/Rules.md Section 8 — avoid premature complexity).

Security note (docs/Security.md Section 5): algorithm_ids are validated
against the fixed SORTING_ALGORITHM_REGISTRY — no arbitrary code path.
"""

from fastapi import APIRouter, HTTPException

from app.schemas.benchmark import BenchmarkRunRequest, BenchmarkRunResponse
from services.benchmark.engine import SORTING_ALGORITHM_REGISTRY, run_benchmark

router = APIRouter()

MAX_INPUT_SIZE = 200_000  # smaller than the single-algorithm cap — running
# N algorithms concurrently multiplies the resource cost of a large input.
MIN_ALGORITHMS = 2  # a "benchmark" implies comparison; single-algorithm
# timing belongs to the regular /algorithms/{id}/execute endpoint.


@router.post("/run", response_model=BenchmarkRunResponse)
def run_benchmark_endpoint(request: BenchmarkRunRequest):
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
    return result.to_dict()
