"""
0/1 Knapsack — Dynamic Programming, with step-tracing over the DP table.

Unlike sorting/graph algorithms, the meaningful state to visualize here is
a 2D table (items x capacity) being filled in. Trace format is therefore
cell-based: each step records which cell was just computed and its value,
so the frontend can animate the table filling up left-to-right, top-to-
bottom (see docs/Design.md — a Matrix/Table visualizer variant, tracked in
docs/Phases.md Phase 7 remaining scope).

Testing note (docs/Testing.md Section 3.2): edge cases required are
empty item list, zero capacity, and a single item that exceeds capacity.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field


@dataclass
class KnapsackTraceStep:
    step: int
    action: str  # "fill_cell"
    item_index: int
    capacity: int
    value: int
    decision: str  # "include" | "exclude" | "skip_too_heavy"


@dataclass
class KnapsackResult:
    algorithm_id: str
    trace: list[KnapsackTraceStep] = field(default_factory=list)
    max_value: int = 0
    selected_items: list[int] = field(default_factory=list)  # indices of items taken
    dp_table: list[list[int]] = field(default_factory=list)
    execution_time_ms: float = 0.0

    def to_dict(self) -> dict:
        return {
            "algorithm_id": self.algorithm_id,
            "trace": [
                {
                    "step": t.step,
                    "action": t.action,
                    "item_index": t.item_index,
                    "capacity": t.capacity,
                    "value": t.value,
                    "decision": t.decision,
                }
                for t in self.trace
            ],
            "max_value": self.max_value,
            "selected_items": self.selected_items,
            "dp_table": self.dp_table,
            "execution_time_ms": round(self.execution_time_ms, 4),
        }


def knapsack_01(weights: list[int], values: list[int], capacity: int) -> KnapsackResult:
    """
    Classic 0/1 Knapsack solved via bottom-up DP.

    dp[i][c] = max value achievable using the first i items with capacity c.
    Every cell fill is traced, including the decision made (include the
    item / exclude it / it was too heavy to even consider).
    """
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    trace: list[KnapsackTraceStep] = []
    step_counter = 0

    start_time = time.perf_counter()

    for i in range(1, n + 1):
        item_weight = weights[i - 1]
        item_value = values[i - 1]
        for c in range(capacity + 1):
            step_counter += 1
            if item_weight > c:
                dp[i][c] = dp[i - 1][c]
                decision = "skip_too_heavy"
            else:
                include_value = item_value + dp[i - 1][c - item_weight]
                exclude_value = dp[i - 1][c]
                if include_value > exclude_value:
                    dp[i][c] = include_value
                    decision = "include"
                else:
                    dp[i][c] = exclude_value
                    decision = "exclude"

            trace.append(
                KnapsackTraceStep(
                    step=step_counter, action="fill_cell", item_index=i - 1,
                    capacity=c, value=dp[i][c], decision=decision,
                )
            )

    # Backtrack through the DP table to recover which items were selected.
    selected: list[int] = []
    c = capacity
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            selected.append(i - 1)
            c -= weights[i - 1]
    selected.reverse()

    elapsed_ms = (time.perf_counter() - start_time) * 1000

    return KnapsackResult(
        algorithm_id="knapsack",
        trace=trace,
        max_value=dp[n][capacity],
        selected_items=selected,
        dp_table=dp,
        execution_time_ms=elapsed_ms,
    )
