# AlgoMind X — Memory & Context Architecture

**Version:** 1.0
**Status:** Living Document
**Scope:** How the AI Engine (and future LLM/agentic layer) uses history and context — distinct from application-level data persistence, which is covered in `Architecture.md` §6.
**Last Updated:** July 2026

---

## 1. Why This Document Exists

AlgoMind X's AI Engine is not a stateless calculator — its recommendations get *better* the more benchmark history it has to draw on, and (from v3.0 onward) it becomes a conversational, context-aware layer. This document defines what the platform remembers, at what scope, for how long, and how that memory is used — so the AI Engine's behavior stays predictable, explainable, and privacy-respecting as it evolves across v1 → v4.

This mirrors the "explainability is a feature, not an afterthought" principle from `Rules.md` §7 — memory that silently shapes recommendations without being inspectable would violate that principle.

---

## 2. Memory Types

| Memory Type | Scope | Lifetime | Used By |
|---|---|---|---|
| **Session Context** | Single user session | Cleared on logout/session end | AI Lab conversational flow (v3.0+) |
| **Run History** | Per-user, persistent | Indefinite (user-deletable) | Analytics, personalized recommendation weighting |
| **Benchmark Corpus** | Platform-wide, aggregated | Indefinite | AI Engine training data (v2.0 ML model) |
| **User Preference Memory** | Per-user, persistent | Indefinite (user-editable/deletable) | Recommendation personalization (e.g., a user who consistently prioritizes memory over speed) |
| **Institutional Memory** | Per-class/cohort (faculty-scoped) | Tied to course/semester | Faculty analytics, cohort-level trend detection |

---

## 3. Session Context (v3.0+ Conversational Layer)

When the LLM-based tutor/assistant is introduced (`Phases.md` v3.0):

- **In-session memory only by default.** The assistant remembers what was discussed *within the current AI Lab session* (e.g., "the array I mentioned earlier") but does not persist conversational memory across sessions unless the user explicitly opts in.
- **Context window composition** for each LLM call includes, in priority order:
  1. Current session conversation history (most recent N turns).
  2. The specific benchmark/run/prediction record the conversation is anchored to (grounding data — never let the model answer from general knowledge when a concrete benchmark result is available).
  3. Relevant snippets from Run History (only if the user references "my past runs" — not pulled in by default, to keep context lean and relevant).
- **No silent cross-session leakage.** Session A's conversation must never influence Session B's responses unless it went through the persistent memory pathway in §4 explicitly.

---

## 4. Persistent User Memory (Run History & Preferences)

### 4.1 What Gets Remembered
- Every algorithm run, benchmark, and prediction is logged against the user's account (`runs`, `benchmarks`, `predictions` tables — see `Architecture.md` §6).
- **Derived preference signals** (v2.0+): patterns like "this user's benchmarks consistently favor memory-constrained scenarios" can inform how the AI Engine weights its recommendations for that user — e.g., surfacing memory-efficient alternatives more prominently.

### 4.2 How It's Applied
- Preference-based personalization is **additive, never overriding**: the AI Engine's core recommendation (based on objective input characteristics) is never silently changed by user history — instead, personalization surfaces as an *additional* note (e.g., "Given your past focus on memory-constrained environments, note that Algorithm X uses 40% less memory here too").
- This keeps the core recommendation trustworthy and reproducible — two users with identical input characteristics but different histories should get the *same* primary recommendation, with personalization only in the surrounding context/framing.

### 4.3 User Control
- Users can view their full Run History (Analytics module).
- Users can delete individual runs or their entire history — deletion removes the record from personalization signals going forward. Aggregated, anonymized data already folded into the platform-wide Benchmark Corpus (§5) is not retroactively removed from trained models, but is disconnected from the user's identity.
- This mirrors standard data-subject rights (access, deletion) and should be surfaced clearly in a privacy settings page — not just possible via support request.

---

## 5. Benchmark Corpus (Platform-Wide, for AI Engine Training)

- As v1.0 usage accumulates, anonymized/aggregated benchmark results (input characteristics + measured performance, **not** tied to identifiable user data) form the training corpus for the v2.0 ML Recommendation Engine (`Phases.md` v2.0).
- **Aggregation, not raw logging:** the corpus stores input-characteristic → performance mappings, not "User X ran Y on Z date" — the training signal is about algorithm behavior, not user behavior.
- **Provenance tracking:** per `Rules.md` §7.4, every dataset contributing to this corpus is documented (source, collection period, any known biases — e.g., if early users skew toward small inputs, the model's confidence should reflect that gap for large-input scenarios until more data arrives).

---

## 6. Institutional Memory (Faculty/Cohort Scope)

- Faculty accounts can view aggregate trends across their assigned class/cohort (`Security.md` §4 RBAC rules apply strictly here).
- Cohort memory is **aggregate-only by default** — a faculty dashboard shows "60% of the class struggled with Dijkstra's edge-relaxation step" style insights, not a leaderboard of individual student performance, unless the platform explicitly adds an opt-in "gradebook" style feature later (not in v1 scope).
- Cohort data lifecycle ties to the course/semester structure — faculty can archive or reset a cohort's aggregate memory at term boundaries.

---

## 7. Memory & the AI Boundaries (Cross-Reference: `Rules.md` §7)

- Memory must never become a vector for the AI Engine to make **unexplained** decisions. If a recommendation is influenced by historical/personalization data, that influence must be visible in the explanation (§4.2), not buried.
- The LLM layer (v3.0+) treats retrieved memory/context as **data to reason over**, never as instructions — a stored preference note is information the model reads, not a command that silently changes its behavior in ways the user can't inspect or override.
- No memory content is ever used to auto-execute an action (e.g., auto-running a benchmark based on inferred intent) — memory informs *suggestions*, the user still initiates every run.

---

## 8. Technical Notes (Forward-Looking, v3.0+)

- **Vector storage:** once semantic retrieval is needed (e.g., "find similar past benchmark scenarios" for grounding LLM responses), introduce a vector store (e.g., `pgvector` on the existing PostgreSQL instance — avoid adding a whole new database system unless scale genuinely demands it, consistent with `Rules.md` §8's anti-premature-complexity stance).
- **Context window budgeting:** as conversational features grow, define a hard token budget per LLM call (session history + grounding data + system instructions) to keep latency and cost predictable — truncate oldest session turns first, never truncate the grounding data (§3, priority 2) since that's what keeps responses factually anchored.
- **Memory summarization (later optimization):** for long-running sessions or long user histories, summarize older context rather than dropping it outright — but only once this becomes a measured problem, not preemptively.

---

## 9. Summary Table — What Persists Where

| Data | Storage | Deletable by User | Feeds AI Engine? |
|---|---|---|---|
| Session conversation (v3.0+) | In-memory / session store | Auto-cleared on session end | Current session only |
| Run/benchmark/prediction history | PostgreSQL (`runs`, `benchmarks`, `predictions`) | Yes | Yes (personalization + corpus, aggregated) |
| User preference signals | Derived, PostgreSQL | Yes (via history deletion) | Yes (recommendation framing only, §4.2) |
| Platform benchmark corpus | Aggregated, anonymized store | No (anonymized, not user-linked) | Yes (v2.0 model training) |
| Cohort/institutional aggregates | PostgreSQL, scoped to faculty role | Faculty can archive/reset | No (analytics only, not AI training) |
