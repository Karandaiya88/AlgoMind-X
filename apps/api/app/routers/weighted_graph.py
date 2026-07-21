"""
Weighted Graph Algorithms API — Dijkstra (Prim/Kruskal/Floyd-Warshall to
follow, same weighted-adjacency input shape). Separate from
app/routers/graph.py because BFS/DFS trace unweighted frontiers while
these algorithms trace running distances — different visualization needs.

Security note (docs/Security.md Section 5): same fixed-registry principle.
"""

from fastapi import APIRouter, HTTPException

from app.schemas.weighted_graph import WeightedGraphExecuteRequest, WeightedGraphExecuteResponse
from services.algorithm.graph import dijkstra

router = APIRouter()

WEIGHTED_GRAPH_ALGORITHM_REGISTRY = {
    "dijkstra": dijkstra,
}

MAX_NODES = 10_000  # per docs/Security.md Section 5.2


@router.get("")
def list_weighted_graph_algorithms():
    return {
        "algorithms": [
            {"id": key, "category": "graph-shortest-path"}
            for key in WEIGHTED_GRAPH_ALGORITHM_REGISTRY
        ]
    }


@router.post("/{algorithm_id}/execute", response_model=WeightedGraphExecuteResponse)
def execute_weighted_graph_algorithm(algorithm_id: str, request: WeightedGraphExecuteRequest):
    algorithm_fn = WEIGHTED_GRAPH_ALGORITHM_REGISTRY.get(algorithm_id)
    if algorithm_fn is None:
        raise HTTPException(
            status_code=404,
            detail={"error": {"code": "ALGORITHM_NOT_FOUND", "message": f"Unknown algorithm '{algorithm_id}'"}},
        )

    adjacency = {
        int(k): [(pair[0], pair[1]) for pair in v]
        for k, v in request.input.adjacency.items()
    }

    if len(adjacency) > MAX_NODES:
        raise HTTPException(
            status_code=422,
            detail={"error": {"code": "INVALID_INPUT_SHAPE", "message": f"Graph exceeds max node count of {MAX_NODES}"}},
        )

    if request.input.start not in adjacency:
        raise HTTPException(
            status_code=422,
            detail={"error": {"code": "INVALID_INPUT_SHAPE", "message": f"Start node {request.input.start} not found in graph"}},
        )

    # Negative-weight guard (docs/Rules.md Section 8 — Dijkstra assumes non-negative weights)
    for neighbors in adjacency.values():
        for _, weight in neighbors:
            if weight < 0:
                raise HTTPException(
                    status_code=422,
                    detail={
                        "error": {
                            "code": "INVALID_INPUT_SHAPE",
                            "message": "Dijkstra does not support negative edge weights. Use Floyd-Warshall/Bellman-Ford instead.",
                        }
                    },
                )

    result = algorithm_fn(adjacency, request.input.start)
    return result.to_dict()
