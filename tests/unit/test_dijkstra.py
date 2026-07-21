"""
Correctness tests for Dijkstra's algorithm in services/algorithm/graph.py
Per docs/Testing.md Section 3.2.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from services.algorithm.graph import dijkstra

#      (1)     (4)
#   0 ----- 1 ----- 3
#   |       |
#  (4)     (1)
#   |       |
#   2 ----- 1 (via node 1, weight already counted)
WEIGHTED_GRAPH = {
    0: [(1, 1), (2, 4)],
    1: [(0, 1), (2, 2), (3, 4)],
    2: [(0, 4), (1, 2)],
    3: [(1, 4)],
}

DISCONNECTED_WEIGHTED_GRAPH = {
    0: [(1, 5)],
    1: [(0, 5)],
    2: [(3, 1)],
    3: [(2, 1)],
}


class TestDijkstra:
    def test_shortest_distance_direct_vs_indirect(self):
        # 0 -> 1 direct (1) is shorter than 0 -> 2 -> 1 (4 + 2 = 6)
        result = dijkstra(WEIGHTED_GRAPH, start=0)
        assert result.distances[1] == 1

    def test_shortest_distance_via_intermediate_node(self):
        # 0 -> 1 -> 2 (1 + 2 = 3) is shorter than 0 -> 2 direct (4)
        result = dijkstra(WEIGHTED_GRAPH, start=0)
        assert result.distances[2] == 3

    def test_shortest_distance_multi_hop(self):
        # 0 -> 1 -> 3 (1 + 4 = 5)
        result = dijkstra(WEIGHTED_GRAPH, start=0)
        assert result.distances[3] == 5

    def test_start_node_distance_is_zero(self):
        result = dijkstra(WEIGHTED_GRAPH, start=0)
        assert result.distances[0] == 0

    def test_unreachable_node_has_infinite_distance(self):
        result = dijkstra(DISCONNECTED_WEIGHTED_GRAPH, start=0)
        assert result.distances[0] == 0
        assert result.distances[1] == 5
        assert result.distances[2] == float("inf")
        assert result.distances[3] == float("inf")

    def test_single_node_no_edges(self):
        result = dijkstra({5: []}, start=5)
        assert result.distances[5] == 0

    def test_trace_visit_actions_match_visited_count(self):
        result = dijkstra(WEIGHTED_GRAPH, start=0)
        visit_steps = [t for t in result.trace if t.action == "visit"]
        assert len(visit_steps) == len(WEIGHTED_GRAPH)
