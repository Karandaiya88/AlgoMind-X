"""
Correctness tests for services/algorithm/n_queens.py
Per docs/Testing.md Section 3.2 — N=1 (trivial), N=2 and N=3 (no valid
solution exist) are the required edge cases.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from services.algorithm.n_queens import n_queens


def is_valid_solution(board: list[int]) -> bool:
    n = len(board)
    for r1 in range(n):
        for r2 in range(r1 + 1, n):
            c1, c2 = board[r1], board[r2]
            if c1 == c2 or abs(c1 - c2) == abs(r1 - r2):
                return False
    return True


class TestNQueens:
    def test_n_equals_1_has_trivial_solution(self):
        result = n_queens(1)
        assert result.solution_count == 1
        assert result.solutions[0] == [0]

    def test_n_equals_2_has_no_solution(self):
        result = n_queens(2)
        assert result.solution_count == 0

    def test_n_equals_3_has_no_solution(self):
        result = n_queens(3)
        assert result.solution_count == 0

    def test_n_equals_4_has_valid_solution(self):
        result = n_queens(4)
        assert result.solution_count == 1
        assert is_valid_solution(result.solutions[0])

    def test_n_equals_8_classic_case(self):
        result = n_queens(8)
        assert result.solution_count == 1
        assert is_valid_solution(result.solutions[0])

    def test_find_all_solutions_for_n_equals_4(self):
        # N=4 has exactly 2 distinct solutions (well-known result)
        result = n_queens(4, find_all=True)
        assert result.solution_count == 2
        for sol in result.solutions:
            assert is_valid_solution(sol)

    def test_trace_is_non_empty_for_solvable_n(self):
        result = n_queens(4)
        assert len(result.trace) > 0

    def test_final_trace_step_is_solution_found(self):
        result = n_queens(4)
        assert result.trace[-1].action == "solution_found"
