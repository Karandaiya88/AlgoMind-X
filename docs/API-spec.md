# AlgoMind X — API Specification

**Version:** 1.0
**Status:** Living Document (formal OpenAPI/Swagger spec to be auto-generated from FastAPI once implementation begins — this document is the source-of-truth contract until then)
**Base URL (dev):** `http://localhost:8000/api/v1`
**Last Updated:** July 2026

---

## 1. Conventions

- All endpoints are prefixed with `/api/v1`.
- All requests/responses are JSON (`Content-Type: application/json`), except file exports (PDF).
- All protected endpoints require `Authorization: Bearer <token>`.
- Timestamps are ISO 8601 UTC (`2026-07-19T10:30:00Z`).
- IDs are UUIDs (string), not sequential integers — avoids enumeration attacks.
- Pagination: `?page=1&limit=20` on all list endpoints, response includes `{ "data": [...], "meta": { "page", "limit", "total" } }`.
- Standard error shape (see `Rules.md` §5):
  ```json
  { "error": { "code": "STRING_CODE", "message": "Human-readable message", "details": {} } }
  ```

---

## 2. Auth API — `/auth`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/signup` | Create a new account (email/password) |
| POST | `/auth/login` | Authenticate, returns access + refresh token |
| POST | `/auth/oauth/google` | Google OAuth login/signup |
| POST | `/auth/refresh` | Exchange refresh token for new access token |
| POST | `/auth/logout` | Invalidate current session/refresh token |
| GET | `/auth/me` | Get current authenticated user profile |

**POST `/auth/login`**
```json
// Request
{ "email": "karan@example.com", "password": "••••••••" }

// Response 200
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "user": { "id": "uuid", "name": "Karan", "role": "student" }
}
```

Errors: `INVALID_CREDENTIALS` (401), `ACCOUNT_NOT_FOUND` (404), `VALIDATION_ERROR` (422).

---

## 3. Algorithms API — `/algorithms`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/algorithms` | List all supported algorithms (metadata, category, complexity) |
| GET | `/algorithms/{id}` | Get metadata for a specific algorithm |
| POST | `/algorithms/{id}/execute` | Run algorithm with step-tracing, returns trace for visualizer |

**POST `/algorithms/{id}/execute`**
```json
// Request
{ "input": { "type": "array", "values": [5, 3, 8, 1, 9] }, "options": { "trace": true } }

// Response 200
{
  "algorithm_id": "quick-sort",
  "trace": [
    { "step": 1, "action": "compare", "indices": [0, 4], "state": [5,3,8,1,9] },
    { "step": 2, "action": "swap", "indices": [0, 4], "state": [9,3,8,1,5] }
  ],
  "result": [1, 3, 5, 8, 9],
  "execution_time_ms": 0.42
}
```

Errors: `ALGORITHM_NOT_FOUND` (404), `INVALID_INPUT_SHAPE` (422), `EXECUTION_TIMEOUT` (408).

---

## 4. Benchmark API — `/benchmark`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/benchmark/run` | Trigger a benchmark job across 2+ algorithms |
| GET | `/benchmark/{run_id}` | Fetch benchmark result (poll if still running) |
| GET | `/benchmark/history` | List past benchmark runs for current user |

**POST `/benchmark/run`**
```json
// Request
{
  "algorithm_ids": ["quick-sort", "merge-sort"],
  "dataset": { "type": "generated", "size": 100000, "distribution": "random" }
}

// Response 202 (async job)
{ "run_id": "uuid", "status": "queued" }
```

**GET `/benchmark/{run_id}`**
```json
// Response 200 (completed)
{
  "run_id": "uuid",
  "status": "completed",
  "results": [
    { "algorithm_id": "quick-sort", "time_ms": 42.1, "memory_kb": 812, "comparisons": 184203 },
    { "algorithm_id": "merge-sort", "time_ms": 38.7, "memory_kb": 1204, "comparisons": 166381 }
  ]
}
```

Statuses: `queued` → `running` → `completed` | `failed`.
Errors: `RUN_NOT_FOUND` (404), `BENCHMARK_FAILED` (500 — includes `details.failed_algorithm_id`).

---

## 5. Prediction API (AI Engine) — `/prediction`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/prediction/recommend` | Get AI-recommended algorithm for given input characteristics |
| GET | `/prediction/{id}` | Fetch a past prediction (with explanation) |

**POST `/prediction/recommend`**
```json
// Request
{ "problem_type": "sorting", "input_characteristics": { "size": 100000, "distribution": "near_sorted" } }

// Response 200
{
  "prediction_id": "uuid",
  "recommended_algorithm": "merge-sort",
  "confidence": 0.87,
  "explanation": "Quick Sort's worst-case behavior is triggered by near-sorted input with a naive pivot strategy, degrading to O(n²). Merge Sort guarantees O(n log n) regardless of input order, making it the safer choice here.",
  "alternatives": [ { "algorithm_id": "quick-sort", "confidence": 0.34 } ]
}
```

Errors: `INSUFFICIENT_DATA` (422 — not enough input characteristics to make a confident call), `MODEL_UNAVAILABLE` (503).

---

## 6. Dashboard API — `/dashboard`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/dashboard/summary` | Aggregated stats: recent runs, top algorithms used, quick links |
| GET | `/dashboard/activity` | Recent activity feed for current user |

---

## 7. Reports API — `/reports`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/reports/generate` | Generate a report from a run/benchmark/prediction |
| GET | `/reports/{id}` | Fetch report metadata |
| GET | `/reports/{id}/export` | Download report as PDF |
| GET | `/reports/{id}/share` | Get/create a shareable read-only link |

**POST `/reports/generate`**
```json
// Request
{ "source_type": "benchmark", "source_id": "uuid" }

// Response 201
{ "report_id": "uuid", "status": "ready", "export_url": "/api/v1/reports/uuid/export" }
```

---

## 8. Analytics API — `/analytics`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/analytics/me` | Personal usage trends (algorithms used, avg performance over time) |
| GET | `/analytics/class/{class_id}` | Aggregate analytics for a faculty-managed cohort (role: faculty/admin only) |

---

## 9. Rate Limits (v1 defaults)

| Endpoint Group | Limit |
|---|---|
| `/auth/*` | 10 req/min per IP |
| `/algorithms/*/execute` | 30 req/min per user |
| `/benchmark/run` | 10 req/min per user |
| `/prediction/recommend` | 20 req/min per user |
| All others | 60 req/min per user |

Exceeding limits returns `429` with `RATE_LIMIT_EXCEEDED` and a `Retry-After` header.

---

## 10. Versioning Policy

- Breaking changes bump the URL version (`/api/v1` → `/api/v2`); non-breaking additions do not.
- Deprecated endpoints get a `Deprecation` header with a sunset date, minimum 90-day notice before removal.
