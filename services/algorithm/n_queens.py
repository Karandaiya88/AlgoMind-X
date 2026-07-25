"""
N-Queens — Backtracking, with step-tracing over the board state.

The meaningful state to visualize here is the board itself (N x N) as
queens are placed and removed during backtracking. Trace format is
board-based: each step records the full board state plus which action
just happened (place / backtrack / solution_found), so the frontend can
animate a chessboard filling in and backing out.

Testing note (docs/Testing.md Section 3.2): N=1 (trivial solution), N=2
and N=3 (no valid solution exist) are the required edge cases.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field


@dataclass
class NQueensTraceStep:
    step: int
    action: str  # "place" | "backtrack" | "solution_found"
    row: int
    col: int | None  # None for backtrack steps that don't place anywhere new
    board: list[int]  # board[row] = col of queen in that row, -1 if empty


@dataclass
class NQueensResult:
    algorithm_id: str
    trace: list[NQueensTraceStep] = field(default_factory=list)
    solutions: list[list[int]] = field(default_factory=list)  # each solution: board[row] = col
    solution_count: int = 0
    execution_time_ms: float = 0.0

    def to_dict(self) -> dict:
        return {
            "algorithm_id": self.algorithm_id,
            "trace": [
                {"step": t.step, "action": t.action, "row": t.row, "col": t.col, "board": list(t.board)}
                for t in self.trace
            ],
            "solutions": self.solutions,
            "solution_count": self.solution_count,
            "execution_time_ms": round(self.execution_time_ms, 4),
        }


def n_queens(n: int, find_all: bool = False) -> NQueensResult:
    """
    Solves N-Queens via backtracking, fully traced.

    find_all=False (default) stops at the first solution found (typical
    for a visualizer demo — full enumeration for large N produces a huge
    trace). find_all=True enumerates every solution (fine for small N,
    e.g. N <= 8, per docs/Security.md-style sizing caution — bounded at
    the API layer).
    """
    board = [-1] * n  # board[row] = col, -1 = empty
    trace: list[NQueensTraceStep] = []
    solutions: list[list[int]] = []
    step_counter = 0

    def is_safe(row: int, col: int) -> bool:
        for prev_row in range(row):
            prev_col = board[prev_row]
            if prev_col == col or abs(prev_col - col) == abs(prev_row - row):
                return False
        return True

    def backtrack(row: int) -> bool:
        nonlocal step_counter
        if row == n:
            solutions.append(list(board))
            step_counter += 1
            trace.append(
                NQueensTraceStep(step=step_counter, action="solution_found", row=row, col=None, board=list(board))
            )
            return not find_all  # stop recursion early unless enumerating all

        for col in range(n):
            if is_safe(row, col):
                board[row] = col
                step_counter += 1
                trace.append(
                    NQueensTraceStep(step=step_counter, action="place", row=row, col=col, board=list(board))
                )
                if backtrack(row + 1):
                    return True
                board[row] = -1
                step_counter += 1
                trace.append(
                    NQueensTraceStep(step=step_counter, action="backtrack", row=row, col=None, board=list(board))
                )
        return False

    start_time = time.perf_counter()
    if n > 0:
        backtrack(0)
    elapsed_ms = (time.perf_counter() - start_time) * 1000

    return NQueensResult(
        algorithm_id="n-queens",
        trace=trace,
        solutions=solutions,
        solution_count=len(solutions),
        execution_time_ms=elapsed_ms,
    )
