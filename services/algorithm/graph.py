"""
Graph traversal algorithms (BFS, DFS) with step-tracing.

Unlike sorting/stack, graph algorithms operate on a node/edge structure,
not a flat array — so the trace format is different (see GraphTraceStep
below) and documented separately for the frontend GraphVisualizer.

Input format: adjacency list, e.g.
    { 0: [1, 2], 1: [0, 3], 2: [0], 3: [1] }

Testing note: see docs/Testing.md Section 3.2 — disconnected graphs are
an explicitly required edge case here.
"""

from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass, field


@dataclass
class GraphTraceStep:
    step: int
    action: str  # "visit" | "discover" | "backtrack"
    node: int | None
    edge: list[int] | None  # [from, to] when an edge is explored
    visited: list[int] = field(default_factory=list)
    frontier: list[int] = field(default_factory=list)  # queue (BFS) or stack (DFS)


@dataclass
class GraphAlgorithmResult:
    algorithm_id: str
    trace: list[GraphTraceStep] = field(default_factory=list)
    result: list[int] = field(default_factory=list)  # visit order
    execution_time_ms: float = 0.0

    def to_dict(self) -> dict:
        return {
            "algorithm_id": self.algorithm_id,
            "trace": [
                {
                    "step": t.step,
                    "action": t.action,
                    "node": t.node,
                    "edge": t.edge,
                    "visited": t.visited,
                    "frontier": t.frontier,
                }
                for t in self.trace
            ],
            "result": self.result,
            "execution_time_ms": round(self.execution_time_ms, 4),
        }


def bfs(adjacency: dict[int, list[int]], start: int) -> GraphAlgorithmResult:
    """Breadth-First Search, fully traced. Handles disconnected graphs
    (nodes unreachable from `start` are simply never visited)."""
    visited: set[int] = {start}
    queue: deque[int] = deque([start])
    trace: list[GraphTraceStep] = []
    order: list[int] = []
    step_counter = 0

    start_time = time.perf_counter()

    step_counter += 1
    trace.append(
        GraphTraceStep(
            step=step_counter, action="discover", node=start, edge=None,
            visited=list(visited), frontier=list(queue),
        )
    )

    while queue:
        current = queue.popleft()
        order.append(current)
        step_counter += 1
        trace.append(
            GraphTraceStep(
                step=step_counter, action="visit", node=current, edge=None,
                visited=list(visited), frontier=list(queue),
            )
        )

        for neighbor in adjacency.get(current, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
                step_counter += 1
                trace.append(
                    GraphTraceStep(
                        step=step_counter, action="discover", node=neighbor,
                        edge=[current, neighbor], visited=list(visited),
                        frontier=list(queue),
                    )
                )

    elapsed_ms = (time.perf_counter() - start_time) * 1000
    return GraphAlgorithmResult(
        algorithm_id="bfs", trace=trace, result=order, execution_time_ms=elapsed_ms
    )


def dfs(adjacency: dict[int, list[int]], start: int) -> GraphAlgorithmResult:
    """Depth-First Search (iterative, explicit stack), fully traced."""
    visited: set[int] = set()
    stack: list[int] = [start]
    trace: list[GraphTraceStep] = []
    order: list[int] = []
    step_counter = 0

    start_time = time.perf_counter()

    while stack:
        current = stack.pop()
        if current in visited:
            continue
        visited.add(current)
        order.append(current)
        step_counter += 1
        trace.append(
            GraphTraceStep(
                step=step_counter, action="visit", node=current, edge=None,
                visited=list(visited), frontier=list(stack),
            )
        )

        # Reverse so left-to-right neighbor order is preserved in traversal.
        for neighbor in reversed(adjacency.get(current, [])):
            if neighbor not in visited:
                stack.append(neighbor)
                step_counter += 1
                trace.append(
                    GraphTraceStep(
                        step=step_counter, action="discover", node=neighbor,
                        edge=[current, neighbor], visited=list(visited),
                        frontier=list(stack),
                    )
                )

    elapsed_ms = (time.perf_counter() - start_time) * 1000
    return GraphAlgorithmResult(
        algorithm_id="dfs", trace=trace, result=order, execution_time_ms=elapsed_ms
    )
