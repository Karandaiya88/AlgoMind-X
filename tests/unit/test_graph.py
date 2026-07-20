"""
Correctness tests for services/algorithm/graph.py
Per docs/Testing.md Section 3.2 — disconnected graphs required.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from services.algorithm.graph import bfs, dfs

# 0 - 1 - 3
# |
# 2       4 (disconnected)
CONNECTED_GRAPH = {0: [1, 2], 1: [0, 3], 2: [0], 3: [1], 4: []}
DISCONNECTED_GRAPH = {0: [1], 1: [0], 2: [3], 3: [2]}


class TestBFS:
    def test_visits_all_reachable_nodes(self):
        result = bfs(CONNECTED_GRAPH, start=0)
        assert set(result.result) == {0, 1, 2, 3}

    def test_start_node_visited_first(self):
        result = bfs(CONNECTED_GRAPH, start=0)
        assert result.result[0] == 0

    def test_disconnected_graph_only_visits_reachable_component(self):
        result = bfs(DISCONNECTED_GRAPH, start=0)
        assert set(result.result) == {0, 1}
        assert 2 not in result.result
        assert 3 not in result.result

    def test_single_node_no_edges(self):
        result = bfs({4: []}, start=4)
        assert result.result == [4]

    def test_breadth_first_order_property(self):
        # In BFS from 0, node 1 and 2 (distance 1) must both come before
        # node 3 (distance 2).
        result = bfs(CONNECTED_GRAPH, start=0)
        assert result.result.index(1) < result.result.index(3)
        assert result.result.index(2) < result.result.index(3)


class TestDFS:
    def test_visits_all_reachable_nodes(self):
        result = dfs(CONNECTED_GRAPH, start=0)
        assert set(result.result) == {0, 1, 2, 3}

    def test_disconnected_graph_only_visits_reachable_component(self):
        result = dfs(DISCONNECTED_GRAPH, start=0)
        assert set(result.result) == {0, 1}

    def test_single_node_no_edges(self):
        result = dfs({4: []}, start=4)
        assert result.result == [4]

    def test_no_duplicate_visits(self):
        result = dfs(CONNECTED_GRAPH, start=0)
        assert len(result.result) == len(set(result.result))
