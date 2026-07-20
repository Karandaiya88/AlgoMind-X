# AlgoMind X — Engineering Rules & Boundaries

**Version:** 1.0
**Status:** Living Document — this is the authoritative rulebook for how AlgoMind X is built.
**Last Updated:** July 2026

---

## 1. Purpose

This document defines **what to do, what to avoid, and where the boundaries are** — for human contributors and for any AI coding assistant (Claude, Copilot, etc.) working on this codebase. Treat this as a contract, not a suggestion list.

---

## 2. Core Engineering Principles

1. **Consistency over cleverness.** A predictable, boring pattern beats a clever one-off solution every time.
2. **Every engine is independently testable.** No engine (`algorithm`, `benchmark`, `ai`) should require spinning up the entire stack to unit test its core logic.
3. **Fail loud in dev, fail safe in prod.** Errors should be verbose and visible locally, but never leak stack traces or internals to end users in production.
4. **No silent failures.** Every catch block either handles the error meaningfully or re-raises it — never swallow errors silently.
5. **Explainability is a feature, not an afterthought.** Every AI recommendation must ship with a reason. No black-box outputs.

---

## 3. Tech Stack Boundaries — What to Use

| Concern | Approved | Avoid |
|---|---|---|
| Frontend framework | Next.js 14 (App Router) | Pages Router (legacy), CRA |
| Styling | Tailwind CSS + shadcn/ui | Inline styles, styled-components, random CSS frameworks |
| State management | React state/context; Zustand if global state grows complex | Redux (overkill for this scope) |
| Animation | Framer Motion | Heavy animation libraries (GSAP) unless a specific need arises |
| Backend framework | FastAPI | Flask, Django (inconsistent with async-first design) |
| ORM | SQLAlchemy + Alembic for migrations | Raw SQL strings scattered in code |
| AI/ML | Scikit-learn, XGBoost, NetworkX (PyTorch reserved for v2+ deep learning needs) | Introducing a new ML framework without an ADR (see §9) |
| Charts | Recharts or Chart.js — pick ONE and stay consistent | Mixing multiple charting libraries |
| Package manager | pnpm (monorepo-friendly) | Mixing npm/yarn/pnpm across the repo |

---

## 4. Coding Standards

### 4.1 General
- TypeScript strict mode is **mandatory** on the frontend — no `any` unless explicitly justified with a comment.
- Python backend uses type hints everywhere; Pydantic models for all request/response schemas.
- All public functions/components get a docstring or JSDoc-style comment explaining purpose, not just parameters.
- No commented-out dead code committed to `main`.

### 4.2 Naming Conventions
- Files: `kebab-case` for components/routes, `snake_case` for Python modules.
- React components: `PascalCase`.
- API routes: RESTful, plural nouns (`/algorithms`, `/benchmarks`), no verbs in the URL.
- DB tables: `snake_case`, plural (`users`, `benchmarks`).

### 4.3 Folder Discipline
- New engine logic goes in `services/<engine-name>`, never directly inside `apps/api`.
- Shared types between frontend and backend live in `packages/shared` — never duplicate a type definition in two places.
- No business logic inside React components beyond UI orchestration — push it into hooks or `packages/shared` utilities.

---

## 5. Error Handling Rules

1. **API errors follow a standard shape:**
   ```json
   { "error": { "code": "STRING_CODE", "message": "Human-readable message", "details": {} } }
   ```
2. **Never expose internal exceptions/stack traces to the client** in production responses.
3. **Every external call (DB, ML model, subprocess) is wrapped** in a try/except with a specific, logged failure path — not a bare `except Exception: pass`.
4. **Benchmark/algorithm execution failures are first-class citizens** — if an algorithm errors out mid-execution (e.g., invalid input), the user must see a clear, specific explanation, not a generic 500.
5. **Timeouts are mandatory** on any algorithm execution or benchmark job — no unbounded execution time.

---

## 6. Security Boundaries

1. **No arbitrary code execution.** Users can supply *data* (arrays, graphs, matrices) but never *code*. Algorithm execution is limited strictly to the pre-implemented, vetted algorithm set (see `PRD.md` §10).
2. **All algorithm execution runs in a resource-isolated context** (CPU/memory/time limits enforced), regardless of how "trusted" the input looks.
3. **Auth tokens** (JWT or session) are validated on every protected route — no relying on frontend-only route guards.
4. **Environment variables** (API keys, DB credentials) are never committed to git. `.env.example` is committed; `.env` is gitignored, always. *(Note: this is a hard-learned rule given the Groq API key incident on the ARIC project — no repeat of that here.)*
5. **Rate limiting** on public-facing endpoints, especially the AI Engine and Benchmark Engine, to prevent abuse/resource exhaustion.
6. **Input validation** happens server-side always, even if the frontend also validates — never trust the client.

---

## 7. AI Engine — Boundaries & Responsible Use

These rules apply specifically to the **AI recommendation engine** (`services/ai`) and to any AI assistant helping build it:

1. **The AI Engine recommends; it never auto-executes irreversible actions.** It suggests an algorithm — the user always makes the final call to run it.
2. **Every recommendation must include a confidence score and a plain-language reason.** No unexplained outputs.
3. **The AI Engine's scope is limited to algorithm selection/performance prediction** — it is not a general-purpose chatbot in v1. (LLM-based conversational tutoring is a distinct, later capability — see `Phases.md` v3.0.)
4. **Training data provenance must be tracked.** Any dataset used to train recommendation models is documented in `ml/datasets/README.md` with source and license.
5. **No overclaiming accuracy.** If the model's confidence is low, the UI must say so — never present a guess as a certainty.
6. **When integrating an LLM (v3.0+),** treat it as a bounded tool: constrain its outputs to structured formats where possible, sanitize/validate before displaying, and never let it execute code or DB writes directly without a human-reviewed path.

---

## 8. What This Project Explicitly Avoids (v1)

- ❌ User-uploaded/custom algorithm code execution (security risk).
- ❌ Real-time multiplayer collaboration (adds infra complexity disproportionate to v1 value).
- ❌ Native mobile apps (responsive web only).
- ❌ Over-engineering the AI Engine with deep learning before there's enough data — start with interpretable, rule-based/statistical models (Scikit-learn), earn the right to add complexity.
- ❌ Introducing microservices prematurely — the monorepo + modular `services/` structure is intentionally kept deployable as a single backend until scale demands otherwise.

---

## 9. Architectural Decision Records (ADRs)

Any decision that changes the tech stack, folder structure, or a core boundary defined in this document requires a short ADR in `docs/adr/NNN-title.md` (context → decision → consequences). This keeps the "why" documented as the project evolves — critical since this is a living blueprint built before full implementation.

---

## 10. Definition of Done (per feature)

A feature is not "done" until:
- [ ] Code follows the standards in §4.
- [ ] Errors are handled per §5.
- [ ] No security boundary from §6 is violated.
- [ ] Relevant tests pass (unit for engines, integration for API routes).
- [ ] UI matches `Design.md` (colors, typography, spacing).
- [ ] No secrets committed (double-check `.env` is gitignored before every push).
