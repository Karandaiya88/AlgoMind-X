"""
Tests for services/benchmark/engine.py
Per docs/Testing.md Section 3.3 — determinism, correctness cross-check,
and per-algorithm error isolation.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from services.benchmark.engine import SORTING_ALGORITHM_REGISTRY, run_benchmark


class TestBenchmarkEngine:
    def test_runs_all_requested_algorithms(self):
        result = run_benchmark(["quick-sort", "merge-sort"], [5, 3, 8, 1, 9])
        algo_ids = [r.algorithm_id for r in result.results]
        assert algo_ids == ["quick-sort", "merge-sort"]

    def test_both_algorithms_produce_correct_sorted_result(self):
        result = run_benchmark(["quick-sort", "merge-sort"], [5, 3, 8, 1, 9])
        assert all(r.result_correct for r in result.results)

    def test_status_is_completed_when_all_succeed(self):
        result = run_benchmark(["quick-sort", "merge-sort"], [3, 1, 2])
        assert result.status == "completed"

    def test_input_size_recorded_correctly(self):
        result = run_benchmark(["quick-sort"], [1, 2, 3, 4, 5])
        assert result.input_size == 5

    def test_time_and_memory_are_non_negative(self):
        result = run_benchmark(["quick-sort", "merge-sort"], list(range(100, 0, -1)))
        for r in result.results:
            assert r.time_ms >= 0
            assert r.memory_kb >= 0

    def test_comparisons_recorded_for_each_algorithm(self):
        result = run_benchmark(["quick-sort", "merge-sort"], [5, 3, 8, 1, 9, 2, 7])
        for r in result.results:
            assert r.comparisons > 0

    def test_empty_input(self):
        result = run_benchmark(["quick-sort", "merge-sort"], [])
        assert result.status == "completed"
        assert all(r.result_correct for r in result.results)

    def test_single_algorithm(self):
        result = run_benchmark(["quick-sort"], [3, 1, 2])
        assert len(result.results) == 1

    def test_all_registered_algorithms_are_runnable(self):
        # Guards against a registry entry that's declared but broken.
        for algo_id in SORTING_ALGORITHM_REGISTRY:
            result = run_benchmark([algo_id], [4, 2, 7, 1])
            assert result.results[0].result_correct
            assert result.results[0].error is None
