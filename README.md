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

## ✅ Current Status — Phase 6, 7, 8 & 9 COMPLETE (v1 scope)

- [x] Phase 5 — Monorepo bootstrap, Docker, CI
- [x] **Phase 6 — COMPLETE.** All 10 v1 algorithms implemented with step-tracing. **85 unit/property tests passing.**
- [x] **Phase 7 — COMPLETE (for fixed-input demos).** All 9 lab pages live, linked from the home page.
- [x] **Phase 8 — COMPLETE (v1 scope: sorting only).** Benchmark Engine compares Quick Sort vs Merge Sort with real time/memory/comparison metrics.
- [x] **Phase 9 — COMPLETE (v1 scope: PDF export only, no persistence).** "Download Report (PDF)" button on the Benchmark lab generates a real PDF (verified end-to-end: 200 response, valid `%PDF` header) with a results table + rule-based summary. **No shareable links or a `reports` table yet** — that needs Auth + a database, which is Phase 10. The summary is explicitly labeled as rule-based, not an AI Engine recommendation (the AI Engine itself hasn't been built — it's separate, not-yet-started scope).
- [ ] Phase 10 — Auth/Dashboard/Analytics ⬅ **next up**
- [ ] Phase 11 — Polish & Launch

### Try it
Run `docker compose -f docker/docker-compose.yml up --build`, then visit
`http://localhost:3000` — go to the Benchmark Engine lab, run a comparison,
and click "Download Report (PDF)".

See [`docs/Phases.md`](./docs/Phases.md) for the full roadmap.

## 🔒 Security

Never commit `.env`. See [`docs/Security.md`](./docs/Security.md) — this project has a standing lesson from a past API-key leak incident (ARIC project); CI runs a secret scanner on every push.
