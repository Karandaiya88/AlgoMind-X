"""
Correctness tests for services/algorithm/knapsack.py
Per docs/Testing.md Section 3.2 — empty items, zero capacity, and an
item exceeding capacity are the required edge cases.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from services.algorithm.knapsack import knapsack_01


class TestKnapsack:
    def test_classic_textbook_case(self):
        # weights=[1,3,4,5], values=[1,4,5,7], capacity=7 -> max value 9
        # (items 1 and 2: weight 3+4=7, value 4+5=9)
        result = knapsack_01(weights=[1, 3, 4, 5], values=[1, 4, 5, 7], capacity=7)
        assert result.max_value == 9

    def test_selected_items_achieve_the_claimed_value(self):
        weights = [1, 3, 4, 5]
        values = [1, 4, 5, 7]
        result = knapsack_01(weights, values, capacity=7)
        total_weight = sum(weights[i] for i in result.selected_items)
        total_value = sum(values[i] for i in result.selected_items)
        assert total_weight <= 7
        assert total_value == result.max_value

    def test_empty_items(self):
        result = knapsack_01(weights=[], values=[], capacity=10)
        assert result.max_value == 0
        assert result.selected_items == []

    def test_zero_capacity(self):
        result = knapsack_01(weights=[2, 3], values=[10, 20], capacity=0)
        assert result.max_value == 0
        assert result.selected_items == []

    def test_single_item_exceeds_capacity(self):
        result = knapsack_01(weights=[10], values=[100], capacity=5)
        assert result.max_value == 0
        assert result.selected_items == []

    def test_single_item_fits_exactly(self):
        result = knapsack_01(weights=[5], values=[100], capacity=5)
        assert result.max_value == 100
        assert result.selected_items == [0]

    def test_dp_table_dimensions(self):
        result = knapsack_01(weights=[1, 2], values=[10, 20], capacity=3)
        assert len(result.dp_table) == 3  # n + 1 rows
        assert len(result.dp_table[0]) == 4  # capacity + 1 columns

    def test_trace_step_count_matches_table_cells(self):
        weights, values, capacity = [1, 2, 3], [6, 10, 12], 5
        result = knapsack_01(weights, values, capacity)
        assert len(result.trace) == len(weights) * (capacity + 1)
