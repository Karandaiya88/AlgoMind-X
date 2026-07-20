# AlgoMind X — Security Document

**Version:** 1.0
**Status:** Living Document
**Last Updated:** July 2026

---

## 1. Security Philosophy

AlgoMind X executes user-influenced input through backend algorithms and (eventually) AI/LLM components. The core security posture is: **users control data, never code.** Every rule below flows from that one principle, plus standard SaaS hygiene (auth, secrets, transport security).

---

## 2. Threat Model (v1 Priorities)

| Threat | Relevant Because | Mitigation Summary |
|---|---|---|
| Arbitrary code execution via crafted input | Algorithm/Benchmark engines process user-supplied data | Strict input schemas, no `eval`/dynamic code paths, whitelisted algorithm set only |
| Resource exhaustion (DoS) | Benchmark Engine runs real compute-intensive jobs | Timeouts, memory caps, rate limiting, job queuing |
| Credential leakage | Backend uses API keys (DB, AI provider, etc.) | `.env`-based secrets, gitignored, secret scanning in CI |
| Broken auth / session hijacking | Multi-role platform (student/faculty/admin) | JWT with short expiry + refresh rotation, HTTPS-only cookies where applicable |
| Data exposure across roles | Faculty can see aggregate class data — must not leak individual student data beyond scope | Role-based access control (RBAC) enforced server-side on every query |
| Report/link leakage | Shareable report links are public-by-link | Unguessable IDs (UUID), optional expiry, no sensitive PII in exported reports |

---

## 3. Authentication & Session Management

- **Password auth:** bcrypt/argon2 hashing (never plaintext, never reversible encryption) — minimum 8 characters enforced client + server side.
- **OAuth (Google):** standard OAuth2 flow; no credentials stored beyond the provider's token exchange.
- **Tokens:** short-lived access token (15 min) + rotating refresh token (7 days), refresh tokens invalidated on logout/password change.
- **Session invalidation:** changing password or role invalidates all existing sessions except the current one.
- **Brute-force protection:** login endpoint rate-limited (see `API-spec.md` §9) + exponential backoff after repeated failures per account.

---

## 4. Authorization (RBAC)

| Role | Access Scope |
|---|---|
| Student | Own runs, benchmarks, predictions, reports only |
| Faculty/Admin | Own data + aggregate (anonymized where appropriate) analytics for their assigned class/cohort |
| Researcher | Own data + access to shared/published datasets (if opted-in by owner) |

**Rule:** every DB query that returns user-scoped data MUST filter by the authenticated user's ID/role server-side — never rely on the frontend to "only show" the right data. This is enforced at the API gateway layer, not the UI layer.

---

## 5. Input Validation & Execution Safety

1. **Schema-first validation:** every endpoint accepting input validates against a strict Pydantic schema (type, shape, size bounds) before it reaches any engine.
2. **Size limits:** array/graph inputs capped at defined maximums (e.g., 1M elements for sorting, 10K nodes for graphs) to prevent resource exhaustion — configurable per environment.
3. **No dynamic code execution:** the Algorithm Engine only ever calls pre-implemented, reviewed algorithm functions from a fixed registry. There is no code path where user input is interpreted as executable code (no `eval`, no dynamic imports based on user strings).
4. **Execution isolation:** each algorithm/benchmark run executes with:
   - A hard timeout (see `Rules.md` §5.5).
   - A memory ceiling.
   - No filesystem/network access from within the execution context.
5. **Future custom-algorithm uploads (post-v1, if ever pursued):** would require a fully sandboxed execution environment (e.g., gVisor/Firecracker-based isolation) — explicitly out of scope until such infrastructure exists. Do not add "run user code" features without this in place first.

---

## 6. Secrets Management

- All secrets (DB credentials, AI provider API keys, JWT signing secret) live in environment variables, never in code.
- `.env.example` committed with placeholder keys; `.env` always gitignored.
- **Historical incident reference:** a Groq API key was previously committed to a GitHub repo during the ARIC project, requiring rotation. AlgoMind X treats this as a standing lesson — see §6.1 below for the concrete preventive measure.

### 6.1 Preventive Measures (non-negotiable)
- Pre-commit hook or CI step running a secret scanner (e.g., `gitleaks` or GitHub's native secret scanning) on every push/PR.
- Secrets rotated immediately if any exposure is suspected — no "wait and see."
- Production secrets managed via the hosting platform's secret manager (Railway/Vercel environment variables), never hardcoded even in Docker images.

---

## 7. Data Protection

- **Transport:** HTTPS enforced everywhere (Vercel/Railway provide this by default) — no HTTP fallback in production.
- **At rest:** PostgreSQL managed instance with provider-level encryption at rest.
- **PII minimization:** collect only what's needed (name, email, role, institution optionally) — no unnecessary personal data collection.
- **Report exports:** must not embed sensitive account data (tokens, internal IDs beyond what's needed) — reports are meant to be shareable.

---

## 8. Dependency & Infrastructure Security

- Automated dependency vulnerability scanning in CI (`npm audit` / `pip-audit` or Dependabot) on every PR.
- Docker images built from minimal, official base images — no unnecessary packages.
- Regular (at least monthly) dependency updates for security patches, not just feature releases.

---

## 9. AI/LLM-Specific Security (v3.0+, forward-looking)

Once the LLM conversational layer (`Phases.md` v3.0) is introduced:
- Treat all LLM output as **untrusted** before display — sanitize before rendering (no raw HTML injection from model output).
- LLM has **no direct DB write access** — any action it "suggests" goes through the same validated API endpoints as a normal user action, with the same RBAC checks applied.
- Prompt injection awareness: if the LLM processes any user-supplied or third-party content (e.g., a plugin's algorithm description), treat that content as data, not as instructions to the model.
- Plugin architecture (v3.0) plugins undergo a review process before being made available — no arbitrary third-party code auto-loaded into the platform.

---

## 10. Incident Response (Lightweight, Solo-Builder Scale)

1. **Detect:** secret scanner alert, unusual error rate spike, or user report.
2. **Contain:** rotate any exposed credential immediately; disable affected endpoint if actively exploited.
3. **Fix:** patch the root cause, add a regression test/CI check where applicable.
4. **Document:** log the incident and fix in `docs/adr/` or a dedicated `docs/incidents.md` — mirrors how the ARIC Groq key incident should have been (and now is, via this document) formally tracked.

---

## 11. Security Checklist (pre-launch, per environment)

- [ ] All secrets in environment variables, `.env` gitignored, verified via `git log -p` scan of history.
- [ ] Secret scanner active in CI.
- [ ] HTTPS enforced, no mixed content.
- [ ] RBAC verified server-side for every user-scoped endpoint.
- [ ] Rate limiting active on auth, benchmark, and prediction endpoints.
- [ ] Input size limits enforced on all algorithm/benchmark inputs.
- [ ] Dependency vulnerability scan passing with no critical/high issues.
- [ ] Report share links use unguessable IDs, no sensitive data embedded.
