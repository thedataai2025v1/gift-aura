# GiftAura

A full-stack gift e-commerce store (giftcart.com-style) — FastAPI + PostgreSQL backend, two React/Vite apps (customer storefront + admin back-office) sharing a typed API client.

Design reference mockups live in [`screenshots/`](screenshots/).

## Documentation

| Document | For | What's in it |
|---|---|---|
| **[docs/USER_MANUAL.md](docs/USER_MANUAL.md)** | Anyone using the site | How to shop as a customer, and how to run the store as an admin/staff member |
| **[docs/DEVELOPER_MANUAL.md](docs/DEVELOPER_MANUAL.md)** | Developers | Setup, project structure, how to add features, testing, and a scaling guide |
| **[docs/architecture.md](docs/architecture.md)** | Developers | ER diagram, sequence diagrams (payments/auth), security posture, portability notes |
| **[docs/COMPLETION_CHECKLIST.md](docs/COMPLETION_CHECKLIST.md)** | Anyone planning next steps | Exactly what's left before this is a real, live, production deployment |
| **[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)** | Whoever deploys it | Step-by-step $0/month hosting (Neon + Render + Vercel) |
| **[docs/PROGRESS.md](docs/PROGRESS.md)** | Whoever resumes development | Phase-by-phase build history, known environment gaps, bugs found & fixed — **read this first when resuming work** |

## Stack

- **Backend**: Python, FastAPI (async), SQLAlchemy 2.0, Alembic, PostgreSQL, JWT auth, Razorpay (test mode) + Cash-on-Delivery
- **Frontend**: pnpm monorepo — `apps/customer` (storefront) and `apps/admin` (back office), both Vite + React + TypeScript + Tailwind CSS v4, sharing `packages/api-client` and `packages/types`

## Project layout

```
backend/          FastAPI app, Alembic migrations, pytest suite
frontend/
  apps/customer/   storefront (Vite dev server, port 5173)
  apps/admin/      back office (Vite dev server, port 5174)
  packages/        api-client, types — shared by both apps
  e2e/             Playwright end-to-end smoke suite
docker-compose.yml PostgreSQL + backend, for local dev
docs/              user/developer manuals, architecture, deployment, progress tracker
```

## Local setup

### Prerequisites
- Python 3.12+
- Node 20+ and `pnpm` (`npm install -g pnpm`)
- Docker Desktop (for PostgreSQL — see `docker-compose.yml`)
- Git (for version control — not required to run the app)

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements-dev.txt
Copy-Item .env.example .env   # then fill in RAZORPAY_* test keys
docker compose up -d db       # from repo root, once Docker is installed
.\.venv\Scripts\alembic upgrade head
.\.venv\Scripts\python -m app.seed.seed   # sample categories/products/tags + admin user
.\.venv\Scripts\uvicorn app.main:app --reload
```

API docs: http://localhost:8000/docs · Health check: http://localhost:8000/health

Seeded admin login: `admin@giftaura.in` / password from `ADMIN_SEED_PASSWORD` env var if set, otherwise the dev default in `app/seed/seed.py`. Every process start writes a fresh timestamped log file to `backend/logs/`.

`/auth/register` and `/auth/login` are rate-limited (20/minute per IP). Product image uploads (admin) are restricted to `image/jpeg`/`png`/`webp`/`gif`, max 5MB. To use S3 instead of local disk storage for media, set `MEDIA_BACKEND=s3` plus `S3_BUCKET`/`S3_REGION`/`S3_ACCESS_KEY_ID`/`S3_SECRET_ACCESS_KEY` in `.env`.

### Frontend

```powershell
cd frontend
pnpm install
pnpm dev:customer   # http://localhost:5173
pnpm dev:admin      # http://localhost:5174
```

New to the app? See **[docs/USER_MANUAL.md](docs/USER_MANUAL.md)** for how to use both the storefront and the admin dashboard. Adding a feature? See **[docs/DEVELOPER_MANUAL.md](docs/DEVELOPER_MANUAL.md)**.

## Testing

```powershell
cd backend; .\.venv\Scripts\pytest    # runs against an in-memory SQLite DB, independent of DATABASE_URL
cd frontend; pnpm test
```

### End-to-end (Playwright)

```powershell
cd frontend/e2e
pnpm exec playwright install chromium   # first time only
pnpm test
```

This spins up a throwaway seeded backend (port 8000) plus both frontend dev servers automatically (`playwright.config.ts` `webServer` array) and drives real Chromium through three flows: browse→cart→COD checkout→confirmation, login→wishlist, and admin login→create product→verify it's live on the storefront.

## Deploying

See **[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)** for a full $0/month deployment walkthrough (Neon Postgres + Render backend + Vercel × 2 frontends). Before deploying, check **[docs/COMPLETION_CHECKLIST.md](docs/COMPLETION_CHECKLIST.md)** for what needs to happen first (real Postgres verification, real Razorpay keys, version control, security rotation).

## Status

**All 5 planned build phases are complete and verified** — scaffold, auth/catalog, cart/checkout/payments, admin dashboard, reviews/wishlist/polish, and final hardening (rate limiting, security headers, a path-traversal fix found during review, S3 storage, Playwright E2E smokes). **See [`docs/PROGRESS.md`](docs/PROGRESS.md) for full details and [`docs/COMPLETION_CHECKLIST.md`](docs/COMPLETION_CHECKLIST.md) for what's left before a real production launch.** The one open item unrelated to the code itself: this dev machine never had Docker/PostgreSQL installed, so the Alembic migrations and full test suite have only been verified against SQLite, not real Postgres.
