# AlgoMind X — Testing Strategy

**Version:** 1.0
**Status:** Living Document
**Last Updated:** July 2026

---

## 1. Testing Philosophy

Given AlgoMind X's core value proposition is **trustworthy, accurate benchmarking and recommendation data**, testing correctness of the Algorithm Engine and Benchmark Engine is non-negotiable — a wrong benchmark number or a mis-implemented algorithm undermines the entire product. Testing priority is:

1. **Algorithm correctness** (highest priority — an incorrect sort/traversal output is a critical bug).
2. **Benchmark measurement reliability** (results must be consistent and reproducible).
3. **API contract stability** (frontend/backend never silently break each other).
4. **UI/UX regressions** (lowest priority for automated coverage in v1 — manual QA acceptable early on).

---

## 2. Testing Pyramid

```
        ┌─────────────┐
        │   E2E (few)  │   Critical user journeys only
        ├─────────────┤
        │ Integration  │   API routes, engine ↔ DB interaction
        │  (moderate)  │
        ├─────────────┤
        │ Unit (many)  │   Algorithm correctness, utils, components
        └─────────────┘
```

---

## 3. Backend Testing (FastAPI / Python)

### 3.1 Tooling
- **Test runner:** `pytest`
- **HTTP testing:** `httpx` + FastAPI's `TestClient`
- **Coverage:** `pytest-cov`, target **≥85% coverage on `services/algorithm` and `services/benchmark`** (highest-risk code), ≥70% elsewhere.
- **Mocking:** `unittest.mock` / `pytest-mock` for external dependencies (DB in unit tests, AI provider calls, etc.)

### 3.2 Algorithm Engine Tests (Critical)
Every algorithm in the v1 set requires:
- **Correctness tests** against known inputs/outputs, including edge cases:
  - Empty input, single-element input.
  - Already-sorted / reverse-sorted input (sorting algorithms).
  - Duplicate values.
  - Disconnected graphs (BFS/DFS/Dijkstra/Prim/Kruskal).
  - Negative weights where relevant (Floyd-Warshall — verify behavior/rejection since Dijkstra doesn't support negatives).
  - No valid solution (N-Queens with N=2 or N=3).
- **Step-trace validity tests:** verify the trace output conforms to the schema and that replaying the trace produces the same final result as the direct output.
- **Property-based testing** (via `hypothesis`) for sorting algorithms — e.g., "output is always a permutation of input, and always non-decreasing" — catches edge cases example-based tests miss.

```python
# Example structure
def test_quick_sort_correctness():
    assert quick_sort([5, 3, 8, 1, 9]) == [1, 3, 5, 8, 9]

def test_quick_sort_empty():
    assert quick_sort([]) == []

def test_quick_sort_duplicates():
    assert quick_sort([4, 2, 4, 1, 2]) == [1, 2, 2, 4, 4]

@given(st.lists(st.integers()))
def test_quick_sort_property(lst):
    result = quick_sort(lst)
    assert sorted(lst) == result
```

### 3.3 Benchmark Engine Tests
- **Determinism checks:** running the same algorithm/input combination multiple times should produce results within an acceptable variance threshold (not identical due to system noise, but not wildly divergent).
- **Timeout enforcement tests:** verify a deliberately slow/infinite-loop-simulating input is correctly terminated at the configured timeout.
- **Resource limit tests:** verify memory-capped execution correctly flags/handles inputs that exceed limits rather than crashing the service.
- **Isolation tests:** verify one benchmark job's failure/resource spike doesn't affect concurrent jobs.

### 3.4 AI Engine Tests
- **Explanation presence test:** every recommendation response includes a non-empty explanation and a confidence score within `[0, 1]`.
- **Regression tests against known scenarios:** e.g., "near-sorted large array → Merge Sort recommended over Quick Sort" — codify expected recommendations for canonical scenarios so future model changes are caught if they regress on well-understood cases.
- **Low-confidence handling test:** when input characteristics are ambiguous/insufficient, verify the API returns `INSUFFICIENT_DATA` or a clearly-flagged low-confidence response rather than a false-confident guess.

### 3.5 API / Integration Tests
- Every endpoint in `API-spec.md` gets at least: one happy-path test, one validation-error test, one auth-failure test (where applicable).
- RBAC tests: verify a student role cannot access faculty-only aggregate analytics endpoints (403), and cannot access another user's runs/reports (404, not leaking existence via a different status code).
- Database integration tests run against a real (test/ephemeral) PostgreSQL instance via Docker in CI — not mocked, since ORM/query correctness matters.

---

## 4. Frontend Testing (Next.js / TypeScript)

### 4.1 Tooling
- **Unit/component:** `Vitest` + `React Testing Library`
- **E2E:** `Playwright`
- **Visual regression (optional, post-v1):** Playwright screenshot comparison for the Visualizer and Benchmark chart components specifically, since these are the most layout/rendering-sensitive.

### 4.2 What to Unit Test
- Shared utility functions (`packages/shared`) — pure logic, high value, cheap to test.
- Visualizer state machine logic (step forward/back/play/pause) — independent of rendering.
- Form validation logic (auth forms, input builders for algorithms).

### 4.3 What to Component Test
- Visualizer renders correct state at a given step index.
- Benchmark comparison chart renders correct data-to-visual mapping (e.g., correct bar heights for given input data) — catches silent chart-library misconfiguration.
- Report card / AI recommendation card renders explanation + confidence correctly, including the low-confidence UI state.

### 4.4 E2E Critical Journeys (Playwright)
1. Sign up → log in → run a sort algorithm in Algorithm Labs → see visualizer animate.
2. Run a benchmark comparing 2 algorithms → view comparison chart → generate a report → download PDF.
3. Request an AI recommendation → verify explanation is displayed.
4. Faculty login → view aggregate class analytics (RBAC-scoped correctly).

These four cover the core value loop end-to-end; expand incrementally as features grow rather than trying to cover every screen in E2E (E2E is expensive to maintain — reserve for what truly matters).

---

## 5. Performance Testing

- **Load testing** (`Locust` or `k6`) on `/benchmark/run` and `/prediction/recommend` — the two most compute-intensive endpoints — before public launch, to validate rate limits and timeout configs are realistic under concurrent load.
- **Frontend performance budget:** Visualizer must maintain smooth animation (target 60fps where feasible) for arrays up to the documented size limits (`Security.md` §5.2) — validated manually with browser DevTools performance profiling, automated Lighthouse CI checks for general page performance.

---

## 6. CI Pipeline (GitHub Actions)

Every PR triggers:
1. Lint (ESLint frontend, `ruff`/`flake8` backend).
2. Type-check (`tsc --noEmit`, `mypy`).
3. Unit + integration tests (backend `pytest`, frontend `vitest`).
4. Secret scan (`gitleaks`).
5. Dependency vulnerability scan.
6. (On `main` merge only) E2E suite against a staging deploy.

**Merge is blocked if any step fails.** No "I'll fix it later" merges to `main` — consistent with the "no silent failures" principle in `Rules.md` §2.4.

---

## 7. Manual QA Checklist (pre-release, supplements automation)

- [ ] Visualizer tested manually for all 10 v1 algorithms with at least one hand-picked "interesting" input each (e.g., worst-case triggering input).
- [ ] Responsive check at mobile/tablet/desktop breakpoints (`Design.md` §9).
- [ ] Accessibility spot-check: keyboard-only navigation through a full user journey.
- [ ] Report PDF export opens correctly and reflects accurate data.
- [ ] Role-based views manually verified for student vs. faculty accounts.

---

## 8. Testing Priorities by Development Phase

| Phase (`Phases.md`) | Testing Focus |
|---|---|
| Phase 6 — Algorithm Engine | Heavy unit + property-based testing (this is the correctness foundation) |
| Phase 7 — Visualizer | Component tests for state/trace rendering |
| Phase 8 — Benchmark Engine | Determinism, timeout, resource-limit tests |
| Phase 9 — Reports | Integration tests for generation + export |
| Phase 10 — Auth/Dashboard | RBAC + auth integration tests |
| Phase 11 — Launch | Full E2E suite + load testing pass |
