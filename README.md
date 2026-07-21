# AlgoMind X

AI-powered Algorithm Intelligence Platform — visualize, benchmark, compare, and get AI-recommended algorithms.

## 📚 Planning Docs

All product/engineering docs live in [`docs/`](./docs):
- [`PRD.md`](./docs/PRD.md) — Product requirements
- [`Architecture.md`](./docs/Architecture.md) — System architecture
- [`Rules.md`](./docs/Rules.md) — Engineering standards & AI boundaries
- [`Phases.md`](./docs/Phases.md) — Roadmap (v1.0 → v4.0)
- [`Design.md`](./docs/Design.md) — Design system
- [`API-spec.md`](./docs/API-spec.md) — API contract
- [`Security.md`](./docs/Security.md) — Security model
- [`Testing.md`](./docs/Testing.md) — Testing strategy
- [`Memory.md`](./docs/Memory.md) — AI Engine memory/context architecture

## 🗂 Structure

```
apps/web        Next.js 14 frontend
apps/api        FastAPI backend gateway
services/       algorithm, benchmark, ai engines
packages/       shared ui, types, config
ml/             datasets, models, training scripts
docs/           this doc set
docker/         Dockerfiles + docker-compose
tests/          unit, integration, e2e
```

## 🚀 Getting Started (Local Dev)

### Prerequisites
- Node.js 20+, pnpm 9+
- Python 3.11+
- Docker (for Postgres, or run everything via docker-compose)

### 1. Environment setup
```bash
cp .env.example .env
# fill in real values — never commit .env
```

### 2. Option A — Full Docker (recommended for first run)
```bash
docker compose -f docker/docker-compose.yml up --build
```
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API docs (Swagger): http://localhost:8000/docs

### 2. Option B — Manual (faster iteration)
```bash
# Backend
cd apps/api
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend (separate terminal, from repo root)
pnpm install
pnpm dev:web
```

### 3. Run tests
```bash
# Backend
cd apps/api && pytest ../../tests/unit --cov=../../services

# Frontend
pnpm test
```

## ✅ Current Status — Phase 6 & 7 in progress (parallel)

- [x] Phase 5 — Monorepo bootstrap, Docker, CI
- [x] Phase 6 (partial) — Quick Sort, Merge Sort, Stack, BFS, DFS, Dijkstra, Prim, Kruskal, Knapsack, **Floyd-Warshall** implemented with step-tracing, **61 unit/property tests passing**
- [ ] Remaining Phase 6 — N-Queens (1 algorithm left, **90% done**)
- [x] Phase 7 (partial) — `AlgorithmVisualizer`, `GraphVisualizer`, `WeightedGraphVisualizer`, `MSTVisualizer`, `KnapsackVisualizer`, **`FloydWarshallVisualizer`** (matrix) built; wired to `/labs/quick-sort`, `/labs/graph-traversal`, `/labs/dijkstra`, `/labs/mst`, `/labs/knapsack`, `/labs/floyd-warshall`
- [ ] Remaining Phase 7 — Wire Merge Sort + Stack lab pages, graph-builder UI (currently fixed example graphs), Board visualizer (N-Queens)
- [ ] Phase 8 — Benchmark Engine

### Try it
Run `docker compose -f docker/docker-compose.yml up --build`, then visit:
- `http://localhost:3000/labs/quick-sort`
- `http://localhost:3000/labs/graph-traversal`
- `http://localhost:3000/labs/dijkstra`
- `http://localhost:3000/labs/mst`
- `http://localhost:3000/labs/knapsack`
- `http://localhost:3000/labs/floyd-warshall`

See [`docs/Phases.md`](./docs/Phases.md) for the full roadmap.

## 🔒 Security

Never commit `.env`. See [`docs/Security.md`](./docs/Security.md) — this project has a standing lesson from a past API-key leak incident (ARIC project); CI runs a secret scanner on every push.
