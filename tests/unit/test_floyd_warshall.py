"""
Correctness tests for services/algorithm/floyd_warshall.py
Per docs/Testing.md Section 3.2 — disconnected pairs and negative weights
are the required edge cases; negative cycle detection is additionally
tested since docs/Rules.md Section 8 calls this out explicitly.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from services.algorithm.floyd_warshall import floyd_warshall

# 0 -(3)-> 1 -(1)-> 2, and 0 -(10)-> 2 direct (longer path)
GRAPH_WITH_SHORTCUT = {
    0: [(1, 3), (2, 10)],
    1: [(2, 1)],
    2: [],
}

DISCONNECTED_GRAPH = {
    0: [(1, 5)],
    1: [],
    2: [(3, 2)],
    3: [],
}

NEGATIVE_WEIGHT_GRAPH = {
    0: [(1, 4)],
    1: [(2, -2)],
    2: [],
}

NEGATIVE_CYCLE_GRAPH = {
    0: [(1, 1)],
    1: [(2, -3)],
    2: [(0, 1)],  # 0 -> 1 -> 2 -> 0 = 1 - 3 + 1 = -1 (negative cycle)
}


class TestFloydWarshall:
    def test_diagonal_is_zero(self):
        result = floyd_warshall(GRAPH_WITH_SHORTCUT)
        for i in range(len(result.distance_matrix)):
            assert result.distance_matrix[i][i] == 0

    def test_finds_shorter_path_via_intermediate(self):
        # 0 -> 1 -> 2 (3 + 1 = 4) beats 0 -> 2 direct (10)
        result = floyd_warshall(GRAPH_WITH_SHORTCUT)
        # nodes sorted: [0, 1, 2] -> indices match directly here
        assert result.distance_matrix[0][2] == 4

    def test_unreachable_pair_is_infinite_on_raw_result(self):
        result = floyd_warshall(DISCONNECTED_GRAPH)
        nodes = sorted(DISCONNECTED_GRAPH.keys())  # [0,1,2,3]
        i, j = nodes.index(0), nodes.index(2)
        assert result.distance_matrix[i][j] == float("inf")

    def test_unreachable_pair_serializes_to_none(self):
        result = floyd_warshall(DISCONNECTED_GRAPH)
        nodes = sorted(DISCONNECTED_GRAPH.keys())
        i, j = nodes.index(0), nodes.index(2)
        serialized = result.to_dict()
        assert serialized["distance_matrix"][i][j] is None

    def test_handles_negative_weights_without_cycle(self):
        result = floyd_warshall(NEGATIVE_WEIGHT_GRAPH)
        assert result.distance_matrix[0][2] == 2  # 4 + (-2)
        assert result.has_negative_cycle is False

    def test_detects_negative_cycle(self):
        result = floyd_warshall(NEGATIVE_CYCLE_GRAPH)
        assert result.has_negative_cycle is True

    def test_single_node(self):
        result = floyd_warshall({0: []})
        assert result.distance_matrix == [[0]]

    def test_trace_length_matches_n_cubed(self):
        n = len(GRAPH_WITH_SHORTCUT)
        result = floyd_warshall(GRAPH_WITH_SHORTCUT)
        assert len(result.trace) == n ** 3
