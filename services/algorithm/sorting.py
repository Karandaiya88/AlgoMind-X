"""
Sorting algorithms with step-tracing support.

Every function here follows the same contract:
    execute(values: list[int]) -> AlgorithmResult

The `trace` produced is consumed directly by the frontend Visualizer
(apps/web) per the schema documented in docs/API-spec.md Section 3.

Testing note: see docs/Testing.md Section 3.2 — every algorithm here
needs correctness tests (empty, single-element, sorted, reverse-sorted,
duplicates) plus a hypothesis property test.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field


@dataclass
class TraceStep:
    step: int
    action: str  # "compare" | "swap" | "partition"
    indices: list[int]
    state: list[int]


@dataclass
class AlgorithmResult:
    algorithm_id: str
    trace: list[TraceStep] = field(default_factory=list)
    result: list[int] = field(default_factory=list)
    execution_time_ms: float = 0.0

    def to_dict(self) -> dict:
        return {
            "algorithm_id": self.algorithm_id,
            "trace": [
                {
                    "step": t.step,
                    "action": t.action,
                    "indices": t.indices,
                    "state": t.state,
                }
                for t in self.trace
            ],
            "result": self.result,
            "execution_time_ms": round(self.execution_time_ms, 4),
        }


def quick_sort(values: list[int]) -> AlgorithmResult:
    """
    Quick Sort with Lomuto partition scheme, fully traced.

    Worst case O(n^2) — e.g. on already-sorted input with a naive
    last-element pivot. This is exactly the scenario the AI Engine
    (services/ai) should flag in favor of Merge Sort. See
    docs/API-spec.md Section 5 for that recommendation example.
    """
    arr = list(values)
    trace: list[TraceStep] = []
    step_counter = {"n": 0}

    def record(action: str, indices: list[int]) -> None:
        step_counter["n"] += 1
        trace.append(
            TraceStep(
                step=step_counter["n"],
                action=action,
                indices=indices,
                state=list(arr),
            )
        )

    def partition(low: int, high: int) -> int:
        pivot = arr[high]
        i = low - 1
        for j in range(low, high):
            record("compare", [j, high])
            if arr[j] <= pivot:
                i += 1
                arr[i], arr[j] = arr[j], arr[i]
                if i != j:
                    record("swap", [i, j])
        arr[i + 1], arr[high] = arr[high], arr[i + 1]
        record("swap", [i + 1, high])
        return i + 1

    def sort(low: int, high: int) -> None:
        if low < high:
            pivot_index = partition(low, high)
            sort(low, pivot_index - 1)
            sort(pivot_index + 1, high)

    start = time.perf_counter()
    if len(arr) > 1:
        sort(0, len(arr) - 1)
    elapsed_ms = (time.perf_counter() - start) * 1000

    return AlgorithmResult(
        algorithm_id="quick-sort",
        trace=trace,
        result=arr,
        execution_time_ms=elapsed_ms,
    )


def merge_sort(values: list[int]) -> AlgorithmResult:
    """
    Merge Sort, fully traced. Guarantees O(n log n) regardless of
    input order/distribution — the safe recommendation for
    near-sorted or adversarial inputs where Quick Sort degrades.
    """
    arr = list(values)
    trace: list[TraceStep] = []
    step_counter = {"n": 0}

    def record(action: str, indices: list[int], snapshot: list[int]) -> None:
        step_counter["n"] += 1
        trace.append(
            TraceStep(
                step=step_counter["n"],
                action=action,
                indices=indices,
                state=list(snapshot),
            )
        )

    def merge_sort_recursive(sub: list[int], offset: int) -> list[int]:
        if len(sub) <= 1:
            return sub
        mid = len(sub) // 2
        left = merge_sort_recursive(sub[:mid], offset)
        right = merge_sort_recursive(sub[mid:], offset + mid)

        merged: list[int] = []
        i = j = 0
        while i < len(left) and j < len(right):
            record("compare", [offset + i, offset + mid + j], arr)
            if left[i] <= right[j]:
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
        merged.extend(left[i:])
        merged.extend(right[j:])

        for k, val in enumerate(merged):
            arr[offset + k] = val
        record("merge", list(range(offset, offset + len(merged))), arr)

        return merged

    start = time.perf_counter()
    if len(arr) > 1:
        merge_sort_recursive(list(arr), 0)
    elapsed_ms = (time.perf_counter() - start) * 1000

    return AlgorithmResult(
        algorithm_id="merge-sort",
        trace=trace,
        result=arr,
        execution_time_ms=elapsed_ms,
    )
