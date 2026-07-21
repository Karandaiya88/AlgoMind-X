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

import heapq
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


# ---------------------------------------------------------------------------
# Dijkstra's Algorithm — weighted shortest path
# ---------------------------------------------------------------------------
#
# Uses a distinct trace step shape (WeightedGraphTraceStep) because, unlike
# BFS/DFS, the meaningful state to visualize is the running `distances` map,
# not just a frontier queue. Kept in this module alongside BFS/DFS since all
# three share the same node/edge domain (see docs/Architecture.md Section 6).
#
# Note (docs/Rules.md Section 8): Dijkstra assumes non-negative edge weights.
# Negative weights are not validated/rejected here yet — that belongs to
# input validation in the API layer (docs/Security.md Section 5), tracked
# as a follow-up before this ships in v1.0.

INF = float("inf")


@dataclass
class WeightedGraphTraceStep:
    step: int
    action: str  # "visit" | "relax" | "no_relax"
    node: int | None
    edge: list[int] | None
    distances: dict[int, float] = field(default_factory=dict)
    visited: list[int] = field(default_factory=list)


@dataclass
class WeightedGraphAlgorithmResult:
    algorithm_id: str
    trace: list[WeightedGraphTraceStep] = field(default_factory=list)
    distances: dict[int, float] = field(default_factory=dict)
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
                    "distances": {
                        str(k): (v if v != INF else None) for k, v in t.distances.items()
                    },
                    "visited": t.visited,
                }
                for t in self.trace
            ],
            "distances": {
                str(k): (v if v != INF else None) for k, v in self.distances.items()
            },
            "execution_time_ms": round(self.execution_time_ms, 4),
        }


def dijkstra(
    weighted_adjacency: dict[int, list[tuple[int, int]]], start: int
) -> WeightedGraphAlgorithmResult:
    """
    Dijkstra's shortest path, fully traced.

    weighted_adjacency: { node: [(neighbor, weight), ...] }
    Handles disconnected/unreachable nodes (their distance stays infinity,
    serialized as `null` in the API response — see to_dict above).
    """
    all_nodes = set(weighted_adjacency.keys())
    for neighbors in weighted_adjacency.values():
        for neighbor, _ in neighbors:
            all_nodes.add(neighbor)

    distances: dict[int, float] = {node: INF for node in all_nodes}
    distances[start] = 0
    visited: set[int] = set()
    heap: list[tuple[int, int]] = [(0, start)]
    trace: list[WeightedGraphTraceStep] = []
    step_counter = 0

    start_time = time.perf_counter()

    while heap:
        current_dist, current = heapq.heappop(heap)
        if current in visited:
            continue
        visited.add(current)
        step_counter += 1
        trace.append(
            WeightedGraphTraceStep(
                step=step_counter, action="visit", node=current, edge=None,
                distances=dict(distances), visited=list(visited),
            )
        )

        for neighbor, weight in weighted_adjacency.get(current, []):
            if neighbor in visited:
                continue
            candidate = current_dist + weight
            step_counter += 1
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                heapq.heappush(heap, (candidate, neighbor))
                trace.append(
                    WeightedGraphTraceStep(
                        step=step_counter, action="relax", node=neighbor,
                        edge=[current, neighbor], distances=dict(distances),
                        visited=list(visited),
                    )
                )
            else:
                trace.append(
                    WeightedGraphTraceStep(
                        step=step_counter, action="no_relax", node=neighbor,
                        edge=[current, neighbor], distances=dict(distances),
                        visited=list(visited),
                    )
                )

    elapsed_ms = (time.perf_counter() - start_time) * 1000
    return WeightedGraphAlgorithmResult(
        algorithm_id="dijkstra", trace=trace, distances=distances, execution_time_ms=elapsed_ms
    )


# ---------------------------------------------------------------------------
# Minimum Spanning Tree — Prim's and Kruskal's Algorithms
# ---------------------------------------------------------------------------
#
# Both reuse the same weighted-adjacency input shape as Dijkstra
# (docs/Architecture.md Section 6) but produce a different kind of trace:
# instead of "distances settling", the meaningful state is "which edges
# have been added to the growing MST so far". Modeled with a dedicated
# trace step type (MSTTraceStep) to keep that distinction explicit rather
# than overloading WeightedGraphTraceStep with MST-specific fields.


@dataclass
class MSTTraceStep:
    step: int
    action: str  # "consider" | "add_edge" | "reject_cycle"
    edge: list[int] | None
    weight: int | None
    mst_edges: list[list[int]] = field(default_factory=list)
    visited: list[int] = field(default_factory=list)  # Prim only; empty for Kruskal


@dataclass
class MSTAlgorithmResult:
    algorithm_id: str
    trace: list[MSTTraceStep] = field(default_factory=list)
    mst_edges: list[list[int]] = field(default_factory=list)
    total_weight: int = 0
    execution_time_ms: float = 0.0

    def to_dict(self) -> dict:
        return {
            "algorithm_id": self.algorithm_id,
            "trace": [
                {
                    "step": t.step,
                    "action": t.action,
                    "edge": t.edge,
                    "weight": t.weight,
                    "mst_edges": t.mst_edges,
                    "visited": t.visited,
                }
                for t in self.trace
            ],
            "mst_edges": self.mst_edges,
            "total_weight": self.total_weight,
            "execution_time_ms": round(self.execution_time_ms, 4),
        }


def prim(weighted_adjacency: dict[int, list[tuple[int, int]]], start: int) -> MSTAlgorithmResult:
    """
    Prim's algorithm, fully traced. Grows the MST outward from `start` by
    always adding the cheapest edge connecting a visited node to an
    unvisited one. Only produces a full spanning tree if the graph is
    connected — disconnected graphs yield a spanning forest fragment
    covering only `start`'s component (documented limitation, same as
    BFS/DFS reachability behavior).
    """
    visited: set[int] = {start}
    trace: list[MSTTraceStep] = []
    mst_edges: list[list[int]] = []
    total_weight = 0
    step_counter = 0

    # min-heap of (weight, from, to)
    heap: list[tuple[int, int, int]] = []
    for neighbor, weight in weighted_adjacency.get(start, []):
        heapq.heappush(heap, (weight, start, neighbor))

    start_time = time.perf_counter()

    while heap:
        weight, frm, to = heapq.heappop(heap)
        step_counter += 1
        if to in visited:
            trace.append(
                MSTTraceStep(
                    step=step_counter, action="reject_cycle", edge=[frm, to], weight=weight,
                    mst_edges=list(mst_edges), visited=list(visited),
                )
            )
            continue

        visited.add(to)
        mst_edges.append([frm, to])
        total_weight += weight
        trace.append(
            MSTTraceStep(
                step=step_counter, action="add_edge", edge=[frm, to], weight=weight,
                mst_edges=list(mst_edges), visited=list(visited),
            )
        )

        for neighbor, next_weight in weighted_adjacency.get(to, []):
            if neighbor not in visited:
                heapq.heappush(heap, (next_weight, to, neighbor))

    elapsed_ms = (time.perf_counter() - start_time) * 1000
    return MSTAlgorithmResult(
        algorithm_id="prim", trace=trace, mst_edges=mst_edges,
        total_weight=total_weight, execution_time_ms=elapsed_ms,
    )


class _DisjointSet:
    """Union-Find with path compression + union by rank, used by Kruskal."""

    def __init__(self, nodes: set[int]) -> None:
        self.parent = {n: n for n in nodes}
        self.rank = {n: 0 for n in nodes}

    def find(self, node: int) -> int:
        if self.parent[node] != node:
            self.parent[node] = self.find(self.parent[node])
        return self.parent[node]

    def union(self, a: int, b: int) -> bool:
        root_a, root_b = self.find(a), self.find(b)
        if root_a == root_b:
            return False  # already connected -> would form a cycle
        if self.rank[root_a] < self.rank[root_b]:
            root_a, root_b = root_b, root_a
        self.parent[root_b] = root_a
        if self.rank[root_a] == self.rank[root_b]:
            self.rank[root_a] += 1
        return True


def kruskal(weighted_adjacency: dict[int, list[tuple[int, int]]]) -> MSTAlgorithmResult:
    """
    Kruskal's algorithm, fully traced. Sorts all edges by weight ascending
    and greedily adds each edge unless it would form a cycle (checked via
    Union-Find). Unlike Prim, doesn't require a start node — it's a global,
    edge-centric approach.
    """
    all_nodes: set[int] = set(weighted_adjacency.keys())
    edges: list[tuple[int, int, int]] = []  # (weight, a, b)
    seen_pairs: set[tuple[int, int]] = set()

    for node, neighbors in weighted_adjacency.items():
        for neighbor, weight in neighbors:
            all_nodes.add(neighbor)
            pair = (min(node, neighbor), max(node, neighbor))
            if pair not in seen_pairs:
                seen_pairs.add(pair)
                edges.append((weight, pair[0], pair[1]))

    edges.sort(key=lambda e: e[0])
    dsu = _DisjointSet(all_nodes)

    trace: list[MSTTraceStep] = []
    mst_edges: list[list[int]] = []
    total_weight = 0
    step_counter = 0

    start_time = time.perf_counter()

    for weight, a, b in edges:
        step_counter += 1
        if dsu.union(a, b):
            mst_edges.append([a, b])
            total_weight += weight
            trace.append(
                MSTTraceStep(
                    step=step_counter, action="add_edge", edge=[a, b], weight=weight,
                    mst_edges=list(mst_edges),
                )
            )
        else:
            trace.append(
                MSTTraceStep(
                    step=step_counter, action="reject_cycle", edge=[a, b], weight=weight,
                    mst_edges=list(mst_edges),
                )
            )

    elapsed_ms = (time.perf_counter() - start_time) * 1000
    return MSTAlgorithmResult(
        algorithm_id="kruskal", trace=trace, mst_edges=mst_edges,
        total_weight=total_weight, execution_time_ms=elapsed_ms,
    )
