from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import algorithms, auth, benchmark, dashboard, floyd_warshall, graph, knapsack, mst, n_queens, report, runs, weighted_graph

app = FastAPI(
    title="AlgoMind X API",
    version="0.1.0",
    description="Backend gateway for the AlgoMind X Algorithm Intelligence Platform.",
)

# Production safety check — fail fast rather than silently running with an
# insecure default JWT secret (docs/Security.md Section 6).
if settings.ENVIRONMENT == "production" and settings.JWT_SECRET == "change-me":
    raise RuntimeError(
        "JWT_SECRET is still the default placeholder in a production environment. "
        "Set a real random secret via the JWT_SECRET environment variable before deploying."
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(algorithms.router, prefix="/api/v1/algorithms", tags=["algorithms"])
app.include_router(graph.router, prefix="/api/v1/graph", tags=["graph"])
app.include_router(weighted_graph.router, prefix="/api/v1/weighted-graph", tags=["weighted-graph"])
app.include_router(mst.router, prefix="/api/v1/mst", tags=["mst"])
app.include_router(knapsack.router, prefix="/api/v1/knapsack", tags=["knapsack"])
app.include_router(floyd_warshall.router, prefix="/api/v1/floyd-warshall", tags=["floyd-warshall"])
app.include_router(n_queens.router, prefix="/api/v1/n-queens", tags=["n-queens"])
app.include_router(benchmark.router, prefix="/api/v1/benchmark", tags=["benchmark"])
app.include_router(runs.router, prefix="/api/v1/runs", tags=["runs"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["dashboard"])
app.include_router(report.router, prefix="/api/v1/reports", tags=["reports"])


@app.get("/health")
def health_check():
    return {"status": "ok"}
