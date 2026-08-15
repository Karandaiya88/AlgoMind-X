# AlgoMind X — Deployment Guide

**Scope note:** this guide gets you from "working locally" to "live on the
internet" using Railway (backend + Postgres) and Vercel (frontend) — the
stack decided in `docs/Architecture.md` Section 8. It assumes free-tier
accounts on both platforms.

---

## Prerequisites

- A GitHub account with this repo pushed to it (Railway and Vercel both
  deploy from a connected GitHub repo — not from a local zip upload).
- A [Railway](https://railway.app) account.
- A [Vercel](https://vercel.com) account.

---

## Part 1 — Backend + Database on Railway

### 1.1 Create the project
1. Railway dashboard → **New Project** → **Deploy from GitHub repo** → select `AlgoMind-X`.
2. Railway will try to auto-detect a service — **delete that auto-detected service** for now (it won't find the right Dockerfile automatically in a monorepo). You'll add it manually in the next step.

### 1.2 Add the Postgres database
1. In the project, **New** → **Database** → **Add PostgreSQL**.
2. Railway provisions it automatically — note that it exposes a `DATABASE_URL` variable on its own service, which you'll reference (not retype) in step 1.4.

### 1.3 Add the API service
1. **New** → **GitHub Repo** → select `AlgoMind-X` again (yes, the same repo — one service per Dockerfile).
2. In the new service's **Settings** tab:
   - **Root Directory**: leave as `/` (repo root — `railway.toml` at the root already points to `docker/Dockerfile.api`).
3. Railway will pick up `railway.toml` automatically (build via `docker/Dockerfile.api`, healthcheck at `/health`).

### 1.4 Set environment variables (API service → Variables tab)

| Variable | Value |
|---|---|
| `DATABASE_URL` | Click "Add Reference" → select the Postgres service's `DATABASE_URL` (don't retype it — Railway wires this automatically and updates it if the DB ever moves) |
| `JWT_SECRET` | A long random string — generate one with `openssl rand -hex 32` locally, paste the output here. **Never reuse the local dev value.** |
| `JWT_ACCESS_EXPIRY_MINUTES` | `15` |
| `JWT_REFRESH_EXPIRY_DAYS` | `7` |
| `ENVIRONMENT` | `production` |
| `FRONTEND_URL` | Your Vercel URL — you won't have this yet on the first pass; come back and set it after Part 2. Use a placeholder like `https://placeholder.vercel.app` for now. |
| `WEB_CONCURRENCY` | `2` (safe starting point for Railway's free/hobby tier) |

Railway auto-injects `PORT` — you don't need to set it (see `docker/entrypoint.api.sh`).

### 1.5 Deploy
Click **Deploy**. Watch the build logs — you should see `Running Alembic migrations...` followed by `Starting Uvicorn on port ...`. Once healthy, Railway shows a public URL like `https://algomind-x-api-production.up.railway.app`.

**Verify it's alive:** visit `https://<your-railway-url>/health` — should return `{"status":"ok"}`. Visit `/docs` for the Swagger UI.

---

## Part 2 — Frontend on Vercel

### 2.1 Import the project
1. Vercel dashboard → **Add New** → **Project** → import `AlgoMind-X` from GitHub.
2. **Root Directory**: set this to `apps/web` (critical — Vercel needs to know the Next.js app isn't at the repo root in this monorepo). `apps/web/vercel.json` handles the rest.

### 2.2 Set environment variables (Vercel project → Settings → Environment Variables)

| Variable | Value |
|---|---|
| `API_URL` | Your Railway backend URL from Part 1.5, e.g. `https://algomind-x-api-production.up.railway.app` |
| `FRONTEND_URL` | Your Vercel URL (Vercel tells you this after the first deploy — you can add it after) |

### 2.3 Deploy
Click **Deploy**. Vercel builds and gives you a URL like `https://algomind-x.vercel.app`.

### 2.4 Close the loop
Go back to **Railway → API service → Variables** and update `FRONTEND_URL` to your real Vercel URL from step 2.3 (replacing the placeholder from step 1.4). Redeploy the API service so the CORS setting picks it up (`app/main.py` reads `FRONTEND_URL` at startup — see `docs/Security.md`).

---

## Part 3 — Verify the full flow, live

1. Visit your Vercel URL.
2. Sign up for an account.
3. Run Quick Sort, check the visualizer works (confirms frontend ↔ backend connectivity over the real internet, not just Docker's internal network).
4. Check `/dashboard` and `/history` — confirms the database write path works in production.
5. Run a Benchmark and download the PDF report — confirms `reportlab` works in the deployed container (pure-Python, no system dependencies, so this should just work).

---

## Production Checklist (docs/Testing.md Section 7, adapted)

- [ ] `JWT_SECRET` is a real random value, not `change-me` (the app refuses to boot in `production` mode if you forget — see `app/main.py`)
- [ ] `.env` was never committed (`git log --all --full-history -- .env` should return nothing)
- [ ] `FRONTEND_URL` on Railway matches the real Vercel URL exactly (including `https://`, no trailing slash)
- [ ] Visited `/health` and `/docs` on the live Railway URL — both respond
- [ ] Signed up, logged in, ran an algorithm, checked Dashboard + History — all live, not just local
- [ ] Downloaded a Benchmark PDF report from the live site

---

## Known Limitations at This Stage

- **No custom domain configured** — you get `*.vercel.app` / `*.up.railway.app` URLs by default. Both platforms support custom domains under their respective Settings → Domains if you have one.
- **No CI gate before deploy** — Railway/Vercel deploy on every push to `main` by default. `.github/workflows/ci.yml` runs tests on PRs but doesn't currently block the Railway/Vercel auto-deploy if `main` is pushed directly. Tightening this (branch protection requiring CI to pass before merge) is a repo-settings change on GitHub, not a code change.
- **Single Railway instance, no autoscaling** — fine for a portfolio/demo project; revisit if real concurrent traffic shows up.
