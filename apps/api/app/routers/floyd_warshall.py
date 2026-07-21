"""
Floyd-Warshall API — All-Pairs Shortest Path.

Security note (docs/Security.md Section 5): O(n^3) complexity means the
node-count guard here is tighter than BFS/DFS/Dijkstra's — a large graph
would be a real resource-exhaustion vector, not just a slow response.
"""

from fastapi import APIRouter, HTTPException

from app.schemas.floyd_warshall import FloydWarshallExecuteRequest, FloydWarshallExecuteResponse
from services.algorithm.floyd_warshall import floyd_warshall

router = APIRouter()

MAX_NODES = 150  # O(n^3) — keep this well below the graph-traversal cap


@router.post("/execute", response_model=FloydWarshallExecuteResponse)
def execute_floyd_warshall(request: FloydWarshallExecuteRequest):
    adjacency = {
        int(k): [(pair[0], pair[1]) for pair in v]
        for k, v in request.input.adjacency.items()
    }

    if len(adjacency) > MAX_NODES:
        raise HTTPException(
            status_code=422,
            detail={
                "error": {
                    "code": "INVALID_INPUT_SHAPE",
                    "message": f"Floyd-Warshall is O(n^3) — graph exceeds max node count of {MAX_NODES}",
                }
            },
        )

    result = floyd_warshall(adjacency)
    return result.to_dict()
