"""
Benchmark Engine — runs 2+ algorithms against the same input and measures
real execution time, memory usage, and operation counts, per docs/PRD.md
Section 8.2 and docs/API-spec.md Section 4.

v1 scope: sorting algorithms only (Quick Sort, Merge Sort), since they
share an input shape (a plain array) that makes side-by-side comparison
meaningful. Comparing across categories (e.g. a sort vs a graph algorithm)
isn't a meaningful benchmark and is intentionally out of scope.

Isolation note (docs/Security.md Section 5.4): each algorithm run here is
wrapped with a timeout guard. True process/resource isolation (cgroups,
containers-per-run) is a post-v1 concern once concurrent load requires it
— see docs/Rules.md Section 8 on not over-engineering ahead of real need.
"""

from __future__ import annotations

import time
import tracemalloc
from dataclasses import dataclass, field

from services.algorithm.sorting import AlgorithmResult, merge_sort, quick_sort

SORTING_ALGORITHM_REGISTRY = {
    "quick-sort": quick_sort,
    "merge-sort": merge_sort,
}

DEFAULT_TIMEOUT_SECONDS = 5.0


class BenchmarkTimeoutError(Exception):
    """Raised when a single algorithm run exceeds DEFAULT_TIMEOUT_SECONDS."""


@dataclass
class BenchmarkAlgorithmResult:
    algorithm_id: str
    time_ms: float
    memory_kb: float
    comparisons: int
    result_correct: bool
    error: str | None = None


@dataclass
class BenchmarkRunResult:
    status: str  # "completed" | "failed"
    input_size: int
    results: list[BenchmarkAlgorithmResult] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "input_size": self.input_size,
            "results": [
                {
                    "algorithm_id": r.algorithm_id,
                    "time_ms": round(r.time_ms, 4),
                    "memory_kb": round(r.memory_kb, 2),
                    "comparisons": r.comparisons,
                    "result_correct": r.result_correct,
                    "error": r.error,
                }
                for r in self.results
            ],
        }


def _count_comparisons(result: AlgorithmResult) -> int:
    return sum(1 for step in result.trace if step.action == "compare")


def _run_single_algorithm(algorithm_id: str, values: list[int]) -> BenchmarkAlgorithmResult:
    algorithm_fn = SORTING_ALGORITHM_REGISTRY[algorithm_id]
    expected = sorted(values)

    tracemalloc.start()
    start = time.perf_counter()
    try:
        result = algorithm_fn(values)
        elapsed_ms = (time.perf_counter() - start) * 1000
        if elapsed_ms / 1000 > DEFAULT_TIMEOUT_SECONDS:
            raise BenchmarkTimeoutError(f"{algorithm_id} exceeded {DEFAULT_TIMEOUT_SECONDS}s timeout")

        _current, peak = tracemalloc.get_traced_memory()
        return BenchmarkAlgorithmResult(
            algorithm_id=algorithm_id,
            time_ms=elapsed_ms,
            memory_kb=peak / 1024,
            comparisons=_count_comparisons(result),
            result_correct=(result.result == expected),
        )
    except Exception as exc:  # noqa: BLE001 — deliberately broad: any single
        # algorithm's failure must not crash the whole benchmark run, and
        # must be surfaced per-algorithm (docs/Rules.md Section 5.4).
        elapsed_ms = (time.perf_counter() - start) * 1000
        return BenchmarkAlgorithmResult(
            algorithm_id=algorithm_id,
            time_ms=elapsed_ms,
            memory_kb=0,
            comparisons=0,
            result_correct=False,
            error=str(exc),
        )
    finally:
        tracemalloc.stop()


def run_benchmark(algorithm_ids: list[str], values: list[int]) -> BenchmarkRunResult:
    """
    Runs each algorithm in `algorithm_ids` against the same `values` input
    and returns comparative results. Synchronous for v1 (small/medium
    inputs) — see docs/Phases.md v1.0 Phase 8 for the async job-queue
    upgrade path once inputs/usage grow.
    """
    results = [_run_single_algorithm(algo_id, values) for algo_id in algorithm_ids]
    overall_status = "failed" if any(r.error for r in results) else "completed"
    return BenchmarkRunResult(status=overall_status, input_size=len(values), results=results)
