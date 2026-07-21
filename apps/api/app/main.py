from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import algorithms, floyd_warshall, graph, knapsack, mst, weighted_graph

app = FastAPI(
    title="AlgoMind X API",
    version="0.1.0",
    description="Backend gateway for the AlgoMind X Algorithm Intelligence Platform.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(algorithms.router, prefix="/api/v1/algorithms", tags=["algorithms"])
app.include_router(graph.router, prefix="/api/v1/graph", tags=["graph"])
app.include_router(weighted_graph.router, prefix="/api/v1/weighted-graph", tags=["weighted-graph"])
app.include_router(mst.router, prefix="/api/v1/mst", tags=["mst"])
app.include_router(knapsack.router, prefix="/api/v1/knapsack", tags=["knapsack"])
app.include_router(floyd_warshall.router, prefix="/api/v1/floyd-warshall", tags=["floyd-warshall"])


@app.get("/health")
def health_check():
    return {"status": "ok"}
