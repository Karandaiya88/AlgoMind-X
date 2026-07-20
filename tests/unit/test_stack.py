"""
Correctness tests for services/algorithm/stack.py
Per docs/Testing.md Section 3.2 conventions.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from services.algorithm.stack import stack_ops


class TestStack:
    def test_push_only(self):
        result = stack_ops([1, 2, 3])
        assert result.result == [1, 2, 3]

    def test_push_and_pop(self):
        result = stack_ops([1, 2, -1])
        assert result.result == [1]

    def test_pop_on_empty_does_not_crash(self):
        result = stack_ops([-1, -1])
        assert result.result == []
        assert result.trace[0].action == "pop_empty"
        assert result.trace[1].action == "pop_empty"

    def test_peek_does_not_modify_stack(self):
        result = stack_ops([1, 2, 0])
        assert result.result == [1, 2]
        assert result.trace[-1].action == "peek"
        assert result.trace[-1].indices == [1]

    def test_empty_operations(self):
        result = stack_ops([])
        assert result.result == []
        assert result.trace == []

    def test_trace_step_numbers_match_operation_order(self):
        result = stack_ops([5, 6, -1, 7])
        assert [t.step for t in result.trace] == [1, 2, 3, 4]
