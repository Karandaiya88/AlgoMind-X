"""
Correctness tests for Prim's and Kruskal's algorithms in
services/algorithm/graph.py. Per docs/Testing.md Section 3.2.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from services.algorithm.graph import kruskal, prim

# Classic small graph with a known minimum spanning tree.
#      (1)     (4)
#   0 ----- 1 ----- 3
#   |       |
#  (4)     (2)
#   |       |
#   2 ------+
# MST: 0-1 (1), 1-2 (2), 1-3 (4) -> total weight 7
MST_GRAPH = {
    0: [(1, 1), (2, 4)],
    1: [(0, 1), (2, 2), (3, 4)],
    2: [(0, 4), (1, 2)],
    3: [(1, 4)],
}


class TestPrim:
    def test_total_weight_is_minimal(self):
        result = prim(MST_GRAPH, start=0)
        assert result.total_weight == 7

    def test_mst_has_n_minus_1_edges(self):
        result = prim(MST_GRAPH, start=0)
        assert len(result.mst_edges) == len(MST_GRAPH) - 1

    def test_all_nodes_reachable_in_mst(self):
        result = prim(MST_GRAPH, start=0)
        nodes_in_mst = set()
        for edge in result.mst_edges:
            nodes_in_mst.update(edge)
        nodes_in_mst.add(0)
        assert nodes_in_mst == set(MST_GRAPH.keys())

    def test_single_node_graph(self):
        result = prim({5: []}, start=5)
        assert result.mst_edges == []
        assert result.total_weight == 0

    def test_starting_node_does_not_change_total_weight(self):
        # MST total weight should be the same regardless of start node
        result_from_0 = prim(MST_GRAPH, start=0)
        result_from_3 = prim(MST_GRAPH, start=3)
        assert result_from_0.total_weight == result_from_3.total_weight


class TestKruskal:
    def test_total_weight_is_minimal(self):
        result = kruskal(MST_GRAPH)
        assert result.total_weight == 7

    def test_mst_has_n_minus_1_edges(self):
        result = kruskal(MST_GRAPH)
        assert len(result.mst_edges) == len(MST_GRAPH) - 1

    def test_no_cycles_in_result(self):
        # Union-Find based cycle check: replay the accepted edges and
        # confirm none of them would have connected an already-connected pair.
        result = kruskal(MST_GRAPH)
        parent = {n: n for n in MST_GRAPH}

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x

        for a, b in result.mst_edges:
            assert find(a) != find(b)
            parent[find(a)] = find(b)

    def test_matches_prim_total_weight(self):
        # Both algorithms must agree on the MST's total weight, even though
        # the edges chosen and traversal order can differ.
        prim_result = prim(MST_GRAPH, start=0)
        kruskal_result = kruskal(MST_GRAPH)
        assert prim_result.total_weight == kruskal_result.total_weight

    def test_single_node_graph(self):
        result = kruskal({5: []})
        assert result.mst_edges == []
        assert result.total_weight == 0
