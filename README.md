# AlgoMind X

AI-powered Algorithm Intelligence Platform — visualize, benchmark, compare, and get AI-recommended algorithms.

## 🎨 Design System v2.0

The UI was redesigned from a generic dark-indigo template to a distinctive
"Lab Notebook + REPL Trace" visual language — amber accent (not indigo),
Spectral serif + IBM Plex Sans/Mono type system, and real Big-O complexity
notation used as the structural device (home page index + every lab page
header) instead of generic numbering. Full rationale in
[`docs/Design.md`](./docs/Design.md).

**Fully migrated:** all 10 lab pages, all 8 visualizer components, home
page, shared `TopBar`/`ComplexityBadge`/`Button`/`PromptLine` components,
design tokens, fonts, global styles. Verified with `tsc --noEmit` (zero
errors) after every pass — not just written and assumed correct.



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
- [ ] Phase 10 — Auth/Dashboard/Analytics ⬅ **in progress**
  - [x] Real PostgreSQL wired up (first actual DB usage in the codebase — Phases 1-9 were entirely stateless)
  - [x] `users` table + Alembic migration, verified against a real local Postgres instance (not just written and assumed correct)
  - [x] Signup / Login / `GET /me` (JWT auth, bcrypt password hashing) — full flow tested end-to-end: signup, login, wrong password, protected route with/without token, duplicate email. All verified against a real database.
  - [x] **Real bug found and fixed during testing:** passlib 1.7.4 is incompatible with bcrypt ≥4.1 (crashes on every password hash with a misleading "password cannot be longer than 72 bytes" error). Switched to using `bcrypt` directly — see `apps/api/app/core/security.py` docstring.
  - [x] Docker Compose fixed to run migrations automatically on container start (`docker/entrypoint.api.sh`) and to use the correct service-name hostnames for both `DATABASE_URL` and `API_URL` (same "localhost inside Docker means the container itself" bug class, caught in both places)
  - [x] Frontend: `/login` and `/signup` pages, `AuthProvider` (token persisted in `localStorage`, session restored on page load via `GET /me`), `TopBar` now shows Sign In/Sign Up or the logged-in user's name + Sign Out
  - [x] **Benchmark history is now tied to logged-in users.** `benchmark_runs` table + migration, verified end-to-end against real Postgres: anonymous benchmark runs work exactly as before (`saved: false`), a logged-in user's runs are persisted (`saved: true`) and appear on the new `/history` page. `GET /benchmark/history` correctly returns 401 when signed out and only ever returns the current user's own runs (verified — ran one anonymous + one authenticated benchmark, history showed exactly the 1 authenticated run).
  - [x] **All 10 lab pages now save run history for logged-in users** — `algorithm_runs` table + migration (`0003`), a shared `save_algorithm_run()` helper wired into all 7 algorithm routers (Quick Sort/Merge Sort/Stack, BFS/DFS, Dijkstra, Prim/Kruskal, Knapsack, Floyd-Warshall, N-Queens). Verified end-to-end against real Postgres: ran Quick Sort + Dijkstra + N-Queens while authenticated (all 3 saved) and Merge Sort anonymously (not saved) — history endpoint returned exactly the 3 authenticated runs, correctly excluding the anonymous one.
  - [x] `/history` page now has two tabs — **Algorithm Runs** (all 10 labs) and **Benchmarks** — each lab page shows a "Saved to history" / "Sign in to save this run" indicator after each execution
  - [x] **Dashboard** — `GET /dashboard/summary` aggregates total runs, most-used algorithm, average execution time, category breakdown, and last-10 recent activity (merged from both `algorithm_runs` and `benchmark_runs`), all scoped to the logged-in user. Verified end-to-end against real Postgres: ran 3× Quick Sort, 1× Merge Sort, 1× N-Queens, 1× Benchmark — dashboard correctly showed 5 algorithm runs, 1 benchmark, "quick-sort" as most-used, correct category counts (sorting: 4, backtracking: 1), and all 6 events in the right chronological order.
  - [ ] Not yet done: Google OAuth, refresh-token rotation, logout/session invalidation server-side (client-side logout only clears the local token for now), faculty/cohort-level analytics (docs/PRD.md Section 8.5 — individual dashboard only so far)
- [ ] Phase 11 — Polish & Launch ⬅ **in progress**
  - [x] **Deployment configs ready:** `railway.toml` (backend, points at `docker/Dockerfile.api`, healthcheck on `/health`), `apps/web/vercel.json` (frontend monorepo build). Full click-by-click deployment walkthrough in [`docs/Deployment.md`](./docs/Deployment.md) — Railway (backend + Postgres) + Vercel (frontend).
  - [x] Production safety check: the app **refuses to boot** if `ENVIRONMENT=production` and `JWT_SECRET` is still the placeholder default — verified this actually blocks startup, not just documented as a rule.
  - [x] CORS now supports multiple origins (`EXTRA_CORS_ORIGINS` env var) for preview deployments, not just a single hardcoded `FRONTEND_URL`.
  - [x] Backend entrypoint respects Railway's dynamic `$PORT` and a configurable worker count (`WEB_CONCURRENCY`) instead of a hardcoded single-worker dev setup.
  - [x] Responsive pass: control rows on lab pages (input/select/button groups) now wrap on narrow viewports instead of overflowing.
  - **Not done — honest limitation:** I cannot actually click through Railway/Vercel's dashboards myself (no live account access from this environment), so the app is **deployment-ready but not yet actually deployed**. `docs/Deployment.md` has the exact steps; you'll need to run through them once with your own accounts.
  - [ ] Still not done: full manual QA pass across breakpoints on a real device, a11y audit with a screen reader, load testing before any real traffic

### Try it
Run `docker compose -f docker/docker-compose.yml up --build`, then visit
`http://localhost:3000` — go to the Benchmark Engine lab, run a comparison,
and click "Download Report (PDF)".

See [`docs/Phases.md`](./docs/Phases.md) for the full roadmap.

## 🔒 Security

Never commit `.env`. See [`docs/Security.md`](./docs/Security.md) — this project has a standing lesson from a past API-key leak incident (ARIC project); CI runs a secret scanner on every push.
