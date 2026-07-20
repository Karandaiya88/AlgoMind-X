# AlgoMind X — Architecture Document

**Version:** 1.0
**Status:** Living Document
**Last Updated:** July 2026

---

## 1. Architecture Overview

AlgoMind X follows a **modular monorepo architecture** with a clear separation between the frontend app, backend API, and specialized engines (Algorithm, Benchmark, AI, Report). This keeps each concern independently testable, scalable, and replaceable without breaking the rest of the system.

```
┌──────────────────────────────────────────────────────────┐
│                        Client (Web)                      │
│              Next.js 14 · TypeScript · Tailwind          │
└───────────────────────────┬──────────────────────────────┘
                             │ REST (JSON) / SSE for live runs
┌───────────────────────────▼─────────────────────────────────┐
│                     FastAPI Gateway (apps/api)              │
│         Auth · Request validation · Routing · Rate limit    │
└──────┬────────────┬───────────┬────────────┬────────────────┘
       │            │           │            │
┌──────▼─────┐ ┌────▼─────┐ ┌──▼───────┐ ┌───▼────────┐
│ Algorithm  │ │Benchmark │ │AI Engine │ │  Report    │
│  Engine    │ │ Engine   │ │(services)│ │  Engine    │
│(services)  │ │(services)│ │          │ │(services)  │
└──────┬─────┘ └────┬─────┘ └───┬──────┘ └───┬────────┘
       │            │           │            │
       └────────────┴──────┬────┴────────────┘
                           │
                  ┌────────▼──────────┐
                  │   PostgreSQL      │
                  │ (Users, Runs,     │
                  │  Benchmarks, etc) │
                  └───────────────────┘
```

---

## 2. Technology Stack

### Frontend
| Layer | Tech |
|---|---|
| Framework | Next.js 14 (App Router) |
| Language | TypeScript |
| Styling | Tailwind CSS |
| Components | shadcn/ui |
| Animation | Framer Motion |
| Icons | Lucide |
| Fonts | Poppins (headings) + Inter (body) |
| Charts | Recharts / Chart.js (for benchmark visualizations) |

### Backend
| Layer | Tech |
|---|---|
| Framework | FastAPI (Python) |
| Language | Python 3.11+ |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Async Jobs | Background Tasks / Celery (post-v1, for heavy benchmark queues) |

### Database
| Layer | Tech |
|---|---|
| Primary DB | PostgreSQL |
| Migrations | Alembic |

### AI / ML
| Layer | Tech |
|---|---|
| Core ML | Python, Scikit-learn |
| Deep Learning (future) | PyTorch |
| Gradient Boosting | XGBoost |
| Graph Algorithms Support | NetworkX |

### DevOps / Deployment
| Layer | Tech |
|---|---|
| Containerization | Docker |
| Frontend Hosting | Vercel |
| Backend Hosting | Railway |
| CI/CD | GitHub Actions |

---

## 3. Repository Structure (Monorepo)

```
AlgoMind-X/
├── apps/
│   ├── web/                  # Next.js frontend
│   └── api/                  # FastAPI backend (gateway)
│
├── services/
│   ├── algorithm/            # Algorithm execution + step-tracing logic
│   ├── benchmark/            # Benchmark orchestration & measurement
│   └── ai/                   # AI recommendation engine
│
├── packages/
│   ├── ui/                   # Shared React component library
│   ├── shared/                # Shared TS types, constants, utils
│   └── config/                # Shared eslint/tsconfig/tailwind config
│
├── ml/
│   ├── datasets/              # Training/benchmark datasets
│   ├── models/                # Trained model artifacts
│   └── training/              # Training scripts/notebooks
│
├── docs/                       # PRD, Architecture, Rules, Phases, Design (this doc set)
├── docker/                     # Dockerfiles, docker-compose
├── tests/                      # Cross-service integration tests
└── .github/                    # CI/CD workflows
```

**Rationale:** `apps/` holds deployable applications. `services/` holds domain logic that the API gateway calls into — this separation means the AI Engine or Benchmark Engine can later be extracted into standalone microservices without a rewrite. `packages/` avoids UI/type duplication across apps. `ml/` is isolated so model training doesn't pollute the application codebase.

---

## 4. Application Flow

### 4.1 Standard Visualization Flow
1. User selects an algorithm in **Algorithm Labs**.
2. Frontend sends input (array/graph/matrix) to `apps/api` → routed to `services/algorithm`.
3. Algorithm Engine executes the algorithm with **step-tracing** enabled (captures state at each operation).
4. Step trace is returned to frontend as a JSON sequence.
5. Frontend animates the trace using the Visualizer component.

### 4.2 Benchmark Flow
1. User selects 2+ algorithms + an input (or generated dataset) in the **Benchmark Screen**.
2. Request goes to `services/benchmark`, which runs each algorithm in an isolated, resource-limited execution context.
3. Execution time, memory, and operation counts are captured per algorithm.
4. Results are persisted to the `benchmarks` table and returned to the frontend as comparison data.
5. User can trigger **Report generation** from these results.

### 4.3 AI Recommendation Flow
1. User provides input characteristics (or lets the platform infer them from a dataset) in the **AI Lab**.
2. Request goes to `services/ai`.
3. AI Engine (v1: rule-based/statistical heuristics informed by historical benchmark data; v2+: trained ML model) scores each candidate algorithm.
4. Best-fit algorithm + confidence score + natural-language explanation is returned.
5. Result is stored as a `prediction` record, linked to the originating benchmark data where applicable.

### 4.4 Report Flow
1. User requests a report from a Run/Benchmark/Prediction.
2. `services/report`-equivalent logic (within Report Engine) compiles inputs, results, charts, and AI explanation into a structured document.
3. Rendered to PDF and/or stored as a shareable read-only link.

---

## 5. Data Flow Principles

- **Frontend never talks directly to engines** — always through the FastAPI gateway (`apps/api`), which handles auth, validation, and rate limiting.
- **Engines are stateless where possible** — they receive input, do work, return output. Persistence happens through the gateway/DB layer, not inside engine logic directly, to keep engines testable in isolation.
- **Long-running operations (large benchmarks) should be async** — return a job ID immediately, let the frontend poll or use SSE/WebSocket for live progress, rather than blocking HTTP requests.

---

## 6. Core Database Entities (see also `Rules.md` for schema conventions)

| Table | Purpose |
|---|---|
| `users` | User accounts |
| `roles` | Role definitions (student, faculty, researcher, admin) |
| `algorithms` | Metadata for each supported algorithm |
| `categories` | Algorithm categories (sorting, graph, DP, etc.) |
| `runs` | Individual visualizer executions |
| `benchmarks` | Benchmark comparison results |
| `datasets` | Saved/generated input datasets |
| `predictions` | AI Engine recommendation outputs |
| `reports` | Generated report metadata + export links |
| `activity_logs` | Audit trail of user actions |
| `settings` | User/app-level configuration |

---

## 7. API Surface (High-Level)

| API Group | Responsibility |
|---|---|
| `/auth` | Login, signup, session/token management |
| `/algorithms` | List/metadata/execute (visualizer trace) |
| `/benchmark` | Trigger + fetch benchmark runs |
| `/prediction` | AI Engine recommendation requests |
| `/dashboard` | Aggregated summary data for the dashboard |
| `/reports` | Generate, fetch, export reports |

Full endpoint-level specification will be expanded into `docs/api-spec.md` (OpenAPI/Swagger, auto-generated by FastAPI) once implementation begins.

---

## 8. Deployment Architecture

- **Frontend (`apps/web`)** → deployed to **Vercel** (edge-optimized, automatic preview deployments per PR).
- **Backend (`apps/api` + services)** → containerized with **Docker**, deployed to **Railway**.
- **Database** → managed PostgreSQL instance (Railway-hosted for v1; migration path to a dedicated managed provider as scale grows).
- **Environments:** `local` → `staging` → `production`, each with isolated environment variables and databases.

---

## 9. Scalability Considerations (Post-v1)

- Benchmark Engine is the most compute-intensive component — plan for a job queue (Celery + Redis) once concurrent benchmark load grows.
- AI Engine model inference can be separated into its own service if latency/resource needs diverge from the rest of the API.
- Consider read replicas for PostgreSQL once analytics/reporting queries grow heavy.
