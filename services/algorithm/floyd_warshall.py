"""
Floyd-Warshall — All-Pairs Shortest Path, with step-tracing over the
distance matrix.

Unlike Dijkstra (single-source), Floyd-Warshall computes shortest paths
between every pair of nodes simultaneously via dynamic programming over
an intermediate-node dimension `k`. The meaningful state to visualize is
the NxN distance matrix being progressively refined as each `k` is
considered — a table pattern, similar to Knapsack's DP table
(services/algorithm/knapsack.py), reused conceptually on the frontend.

Handles negative edge weights (unlike Dijkstra — docs/Rules.md Section 8)
but not negative cycles, which are detected and flagged rather than
silently producing an incorrect result.

Testing note (docs/Testing.md Section 3.2): disconnected node pairs and
negative-weight edges are the required edge cases here.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

INF = float("inf")


@dataclass
class FloydWarshallTraceStep:
    step: int
    k: int  # intermediate node being considered
    i: int
    j: int
    updated: bool  # True if dist[i][j] was improved via k
    value: float


@dataclass
class FloydWarshallResult:
    algorithm_id: str
    trace: list[FloydWarshallTraceStep] = field(default_factory=list)
    distance_matrix: list[list[float | None]] = field(default_factory=list)
    has_negative_cycle: bool = False
    execution_time_ms: float = 0.0

    def to_dict(self) -> dict:
        return {
            "algorithm_id": self.algorithm_id,
            "trace": [
                {
                    "step": t.step,
                    "k": t.k,
                    "i": t.i,
                    "j": t.j,
                    "updated": t.updated,
                    "value": None if t.value == INF else t.value,
                }
                for t in self.trace
            ],
            "distance_matrix": [
                [None if v == INF else v for v in row] for row in self.distance_matrix
            ],
            "has_negative_cycle": self.has_negative_cycle,
            "execution_time_ms": round(self.execution_time_ms, 4),
        }


def floyd_warshall(weighted_adjacency: dict[int, list[tuple[int, int]]]) -> FloydWarshallResult:
    """
    weighted_adjacency: { node: [(neighbor, weight), ...] }, weights may be
    negative. Nodes are re-indexed to 0..n-1 internally for a dense matrix;
    the returned distance_matrix follows that same 0..n-1 order (node id
    to matrix-index mapping is the sorted node id list).
    """
    nodes = sorted(weighted_adjacency.keys())
    n = len(nodes)
    index_of = {node: i for i, node in enumerate(nodes)}

    dist: list[list[float]] = [[INF] * n for _ in range(n)]
    for i in range(n):
        dist[i][i] = 0
    for node, neighbors in weighted_adjacency.items():
        for neighbor, weight in neighbors:
            if neighbor in index_of:
                dist[index_of[node]][index_of[neighbor]] = weight

    trace: list[FloydWarshallTraceStep] = []
    step_counter = 0

    start_time = time.perf_counter()

    for k in range(n):
        for i in range(n):
            for j in range(n):
                step_counter += 1
                candidate = dist[i][k] + dist[k][j]
                if dist[i][k] != INF and dist[k][j] != INF and candidate < dist[i][j]:
                    dist[i][j] = candidate
                    trace.append(
                        FloydWarshallTraceStep(step=step_counter, k=k, i=i, j=j, updated=True, value=candidate)
                    )
                else:
                    trace.append(
                        FloydWarshallTraceStep(step=step_counter, k=k, i=i, j=j, updated=False, value=dist[i][j])
                    )

    has_negative_cycle = any(dist[i][i] < 0 for i in range(n))

    elapsed_ms = (time.perf_counter() - start_time) * 1000

    return FloydWarshallResult(
        algorithm_id="floyd-warshall",
        trace=trace,
        distance_matrix=dist,
        has_negative_cycle=has_negative_cycle,
        execution_time_ms=elapsed_ms,
    )
