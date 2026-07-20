"""
Correctness tests for services/algorithm/sorting.py

Follows docs/Testing.md Section 3.2:
- Known input/output cases
- Edge cases: empty, single-element, sorted, reverse-sorted, duplicates
- Property-based test via hypothesis
"""

import sys
from pathlib import Path

# Allow running pytest from repo root without a full package install yet.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hypothesis import given
from hypothesis import strategies as st

from services.algorithm.sorting import merge_sort, quick_sort

ALGORITHMS = [quick_sort, merge_sort]


class TestQuickSort:
    def test_basic_correctness(self):
        result = quick_sort([5, 3, 8, 1, 9])
        assert result.result == [1, 3, 5, 8, 9]

    def test_empty_input(self):
        result = quick_sort([])
        assert result.result == []
        assert result.trace == []

    def test_single_element(self):
        result = quick_sort([42])
        assert result.result == [42]

    def test_already_sorted(self):
        result = quick_sort([1, 2, 3, 4, 5])
        assert result.result == [1, 2, 3, 4, 5]

    def test_reverse_sorted(self):
        result = quick_sort([5, 4, 3, 2, 1])
        assert result.result == [1, 2, 3, 4, 5]

    def test_duplicates(self):
        result = quick_sort([4, 2, 4, 1, 2])
        assert result.result == [1, 2, 2, 4, 4]

    def test_trace_is_non_empty_for_multi_element_input(self):
        result = quick_sort([3, 1, 2])
        assert len(result.trace) > 0
        # every step in the trace should have monotonically increasing step numbers
        step_numbers = [s.step for s in result.trace]
        assert step_numbers == sorted(step_numbers)


class TestMergeSort:
    def test_basic_correctness(self):
        result = merge_sort([5, 3, 8, 1, 9])
        assert result.result == [1, 3, 5, 8, 9]

    def test_empty_input(self):
        result = merge_sort([])
        assert result.result == []

    def test_single_element(self):
        result = merge_sort([42])
        assert result.result == [42]

    def test_duplicates(self):
        result = merge_sort([4, 2, 4, 1, 2])
        assert result.result == [1, 2, 2, 4, 4]


class TestPropertyBased:
    @given(st.lists(st.integers(min_value=-10_000, max_value=10_000)))
    def test_quick_sort_is_a_correct_permutation(self, lst):
        result = quick_sort(lst)
        assert result.result == sorted(lst)

    @given(st.lists(st.integers(min_value=-10_000, max_value=10_000)))
    def test_merge_sort_is_a_correct_permutation(self, lst):
        result = merge_sort(lst)
        assert result.result == sorted(lst)
