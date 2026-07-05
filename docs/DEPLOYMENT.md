# GiftAura — Zero-Cost Deployment Guide

How to put GiftAura on the real internet without paying anything, using free tiers that are genuinely free-forever for a low-traffic hobby/portfolio deployment (not just free trials that expire). Read the caveats in each section — "free" always comes with a limit or a tradeoff, and this guide is upfront about what they are.

> **Honesty note**: this guide is written from documented, well-established free-tier offerings and standard deployment patterns for this exact stack (FastAPI + Docker, Vite SPAs, Postgres). Unlike the rest of this codebase — where every claim in `PROGRESS.md` was earned by actually running the command and watching it work — **these exact steps have not been executed end-to-end against live Neon/Render/Vercel accounts** in the course of building this project (no accounts were available to test with). Treat this as a well-researched starting point, and expect to troubleshoot minor platform-specific friction (dashboards change their exact button labels over time).

## The architecture

```
┌─────────────────────┐        ┌─────────────────────┐
│  Vercel (free)        │        │  Vercel (free)        │
│  apps/customer         │        │  apps/admin           │
│  <you>.vercel.app      │        │  <you>-admin.vercel.app│
└──────────┬─────────────┘        └──────────┬─────────────┘
           │  /api/* and /media/* proxied via vercel.json rewrites
           └───────────────────┬───────────────────────────┘
                                ▼
                    ┌───────────────────────┐
                    │  Render (free)          │
                    │  FastAPI backend        │
                    │  <you>.onrender.com     │
                    └───────────┬─────────────┘
                                ▼
                    ┌───────────────────────┐
                    │  Neon (free)            │
                    │  Serverless PostgreSQL  │
                    └───────────────────────┘
```

| Layer | Service | Free tier limit that matters | Cost |
|---|---|---|---|
| Customer + Admin frontends | [Vercel](https://vercel.com) | 100GB bandwidth/month, unlimited deployments (Hobby plan) | $0 forever |
| Backend API | [Render](https://render.com) | 750 shared instance-hours/month, **sleeps after 15 min idle** (cold start ~30-50s on next request) | $0 forever |
| Database | [Neon](https://neon.tech) | 0.5GB storage, generous compute hours on the free plan | $0 forever |
| Product images | Local disk (default) or [Cloudinary](https://cloudinary.com) | Local disk is **not persistent** on Render's free tier across redeploys — see §5 | $0 forever |

The Render cold-start is the main real UX cost of "free": the first request after 15 minutes of no traffic takes 30-50 seconds while the container wakes up. Fine for a demo/portfolio; not fine for a real storefront expecting instant responses at all hours — see `COMPLETION_CHECKLIST.md` if you outgrow this.

---

## 1. Prerequisites

- A GitHub account, with this repository pushed to it. **Git isn't installed on the machine this project was built on** — install Git, then:
  ```powershell
  cd c:\Lak-Learn\Lak_AI\gift_aura_online_store
  git init
  git add -A
  git commit -m "Initial commit"
  # create a new empty repo on github.com, then:
  git remote add origin https://github.com/<you>/gift-aura.git
  git push -u origin main
  ```
- Free accounts on [neon.tech](https://neon.tech), [render.com](https://render.com), and [vercel.com](https://vercel.com) — all support signing up with your GitHub account directly.

## 2. Database — Neon

1. Create a new Neon project. Note the connection string it gives you — it looks like:
   ```
   postgresql://<user>:<password>@<endpoint>.neon.tech/<dbname>?sslmode=require
   ```
2. Convert it to the async form our backend expects (swap the driver prefix):
   ```
   postgresql+asyncpg://<user>:<password>@<endpoint>.neon.tech/<dbname>?ssl=require
   ```
3. **Run migrations and seed from your local machine, pointed at Neon** (simplest option — no need to configure a one-off job on the hosting platform):
   ```powershell
   cd backend
   $env:DATABASE_URL = "postgresql+asyncpg://<user>:<password>@<endpoint>.neon.tech/<dbname>?ssl=require"
   .\.venv\Scripts\alembic upgrade head
   .\.venv\Scripts\python -m app.seed.seed
   ```
   Neon allows external connections by default, so this works from anywhere with internet access.

## 3. Backend — Render

1. **New → Web Service** → connect your GitHub repo.
2. **Root Directory**: `backend`
3. **Environment**: Docker (Render will build the existing `backend/Dockerfile` as-is — nothing to change).
4. **Instance Type**: Free.
5. **Environment variables** (Render's dashboard → Environment tab) — set every value from `backend/.env.example`, at minimum:
   | Key | Value |
   |---|---|
   | `DATABASE_URL` | the Neon connection string from §2 |
   | `JWT_SECRET_KEY` | a real random string (e.g. `python -c "import secrets; print(secrets.token_urlsafe(48))"`) — **never reuse the placeholder** |
   | `ENV` | `production` (this flips refresh-token cookies to `Secure`, matching `app/api/v1/auth.py`'s `secure=settings.env != "dev"` check) |
   | `CORS_ORIGINS` | `["https://<your-customer-app>.vercel.app","https://<your-admin-app>.vercel.app"]` — fill in after step 4, then redeploy |
   | `RAZORPAY_KEY_ID` / `RAZORPAY_KEY_SECRET` | your Razorpay **test-mode** keys (free to obtain, see `COMPLETION_CHECKLIST.md`) |
   | `MEDIA_BACKEND` | `local` to start (see §5's caveat), or `s3` if you've set up a bucket |
   | `ADMIN_SEED_PASSWORD` | set this **before** running the seed script if you want a non-default admin password |
6. Deploy. Render gives you a URL like `https://gift-aura-backend.onrender.com` — this is your backend's public address.
7. Confirm it's alive: `https://gift-aura-backend.onrender.com/health` should return `{"status": "ok", ...}` (allow 30-50s if it's been asleep).

## 4. Frontend — Vercel (× 2 projects)

Create **two separate Vercel projects** from the same GitHub repo — one per app, matching the "two independent Vite apps" architecture decision from earlier in this build.

For each project:
1. **Import** the repo, then set:
   - **Root Directory**: `frontend/apps/customer` (or `frontend/apps/admin` for the second project)
   - **Framework Preset**: Vite (Vercel usually auto-detects this)
   - Vercel automatically detects the pnpm workspace (via `pnpm-workspace.yaml` at the repo root) and runs `pnpm install` from the repo root before building — no extra config needed for install.
2. **Add a `vercel.json`** in each app's folder (`frontend/apps/customer/vercel.json` and `frontend/apps/admin/vercel.json`) so `/api/*` and `/media/*` requests are transparently proxied to your Render backend — this means **zero code changes** to the frontend (it already calls relative `/api/v1/...` paths, matching how the Vite dev proxy works locally) and **no CORS configuration needed at all**, since the browser sees everything as same-origin:
   ```json
   {
     "rewrites": [
       { "source": "/api/:path*", "destination": "https://gift-aura-backend.onrender.com/api/:path*" },
       { "source": "/media/:path*", "destination": "https://gift-aura-backend.onrender.com/media/:path*" }
     ]
   }
   ```
   Replace the destination with your actual Render URL. Commit this file and redeploy.
3. Deploy. Vercel gives you a URL like `https://gift-aura.vercel.app` (customer) and `https://gift-aura-admin.vercel.app` (admin).
4. Go back to Render and set `CORS_ORIGINS` to include both Vercel URLs (belt-and-suspenders — the Vercel rewrite makes requests same-origin so CORS shouldn't even trigger, but it's good practice to keep this accurate in case something ever calls the API directly cross-origin).

**Why the rewrite approach instead of an environment variable for the API base URL**: it requires editing zero application source files. The alternative (adding a `VITE_API_BASE_URL` env var and reading it in `apiClient.ts`) is arguably more conventional and is a reasonable follow-up if you'd rather avoid the Vercel-specific `vercel.json` mechanism — it's a small, well-contained change (both apps' `lib/apiClient.ts` files) if you'd like it done.

## 5. Media storage — the free-tier caveat

**Render's free tier disk is ephemeral**: anything written to `backend/media/` (the `LocalStorage` default) disappears on every redeploy and periodically even without one. This is fine for a pure demo where you don't mind re-uploading product images occasionally, but not fine for anything real.

Two options:
- **Accept it for now** — leave `MEDIA_BACKEND=local`. Product images uploaded via the admin app will vanish on redeploy; re-run the seed script (which regenerates its own placeholder SVGs) or re-upload images after each deploy.
- **Use Cloudinary's free tier** (25 credits/month, roughly 25GB combined storage+bandwidth for typical image sizes — more than enough here) for actually-persistent images. This needs a small new `CloudinaryStorage` class implementing the existing `StorageBackend` interface in `app/services/media_service.py` (the same shape as the existing `S3Storage` — roughly 20 lines using Cloudinary's Python SDK) — **not yet implemented**, tracked in `COMPLETION_CHECKLIST.md`. Ask for this to be built if you want persistent images without paying for S3.

## 6. Post-deploy checklist

- [ ] Visit the customer app URL, browse a category, register an account, add something to cart, and complete a COD checkout — this exercises frontend→Vercel-rewrite→Render→Neon end to end.
- [ ] Visit the admin app URL and log in with the seeded admin account (or your custom `ADMIN_SEED_PASSWORD`).
- [ ] Confirm the health check still returns 200 after the free-tier cold start (hit it once to wake the service, wait, then check the frontend loads without a 502).
- [ ] Push the GitHub Actions workflow (`.github/workflows/ci.yml`, already in the repo) by making any commit — confirm it goes green, which is also your first real verification of migrations against a dockerized Postgres in CI.

## 7. Keeping it at $0

- Watch Render's dashboard for instance-hours used — 750/month is shared across all your free services on that account; one always-on backend consumes roughly 720 hours by itself if it never slept, so in practice the free tier's 15-minute sleep behavior is what keeps you under the limit, not something to fight against.
- Neon's free tier storage cap (0.5GB) is very unlikely to be hit by product/order/user data at hobby scale — a gift store's rows are small; you'd need tens of thousands of orders before this becomes a concern.
- Vercel's Hobby plan bandwidth (100GB/month) comfortably covers a low-traffic storefront; it's the frontend static assets that count here, not API traffic (which flows through Render).
- If any of these limits become real constraints, that's a good problem to have — see `DEVELOPER_MANUAL.md` §8 for what scaling past free tiers looks like.
