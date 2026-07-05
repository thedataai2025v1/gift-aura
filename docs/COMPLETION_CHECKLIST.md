# GiftAura — Completion Checklist

What's actually done, what's left, and in what order to tackle it. This is the "how far from truly finished" companion to [`PROGRESS.md`](PROGRESS.md) (which tracks phase-by-phase build history) — read `PROGRESS.md` for *how we got here*, read this for *what's left to do next*.

## Where things stand

All 5 originally planned build phases are complete: scaffold, auth + catalog, cart/checkout/payments, admin dashboard, reviews/wishlist/polish, and a final hardening pass (rate limiting, security headers, a path-traversal vulnerability found and fixed, S3 storage backend, Playwright E2E suite). 132 backend tests and 3 end-to-end browser tests are all green. **The application is feature-complete and fully usable today**, entirely on SQLite, with no external services actually connected (Razorpay keys are placeholders, no real S3/Cloudinary bucket configured).

Everything below is what stands between "feature-complete on a dev machine" and "a real, live, production deployment."

## Checklist, in the order it makes sense to do them

### 1. Verify against real PostgreSQL (blocking, do first)
- [ ] Install Docker Desktop (or a native PostgreSQL install) — **not done in this environment**, the single biggest open item.
- [ ] `docker compose up -d db`, then `alembic upgrade head` against it, then run the seed script.
- [ ] Manually exercise the main flows (register, browse, checkout both COD and Razorpay-mocked-if-no-real-keys, admin login) against the real Postgres-backed API — the automated test suite will keep using SQLite regardless (by design, see `DEVELOPER_MANUAL.md` §6), so this step has to be manual or a small ad-hoc script.
- **Why first**: every other step downstream (deployment, load testing) assumes this works. It should — models were written to be portable on purpose — but "should" and "verified" aren't the same claim.

### 2. Get real external service credentials
- [ ] **Razorpay**: sign up at razorpay.com, get test-mode API keys (free, no cost), put them in `.env` as `RAZORPAY_KEY_ID`/`RAZORPAY_KEY_SECRET`. Only then can `/checkout/razorpay-order` and the browser payment popup actually be exercised end-to-end (currently only verified via mocked-signature tests, never a live payment).
- [ ] Decide on **live** Razorpay keys only once you're ready to accept real payments — test mode is fine indefinitely for a demo/portfolio deployment.
- [ ] **Persistent media storage**: `LocalStorage` (current default) writes to local disk, which doesn't survive a redeploy on most free hosting platforms and doesn't work at all across multiple backend replicas. Either provision a real S3 bucket (has a free tier for the first 12 months on AWS, not free forever) or use a free-forever alternative like Cloudinary — see `DEPLOYMENT.md` for the zero-cost recommendation and what a `CloudinaryStorage` adapter would need to look like (not yet implemented; mirrors the existing `S3Storage` class in `app/services/media_service.py`, roughly 20 lines).

### 3. Source control and CI
- [ ] Install Git (not present in this dev environment) and run `git init` — **there is currently no version control on this project at all.**
- [ ] Push to a GitHub repository.
- [ ] The GitHub Actions workflow already exists at `.github/workflows/ci.yml` (backend pytest + frontend lint/test/build) but **has never actually run** since there's no remote to trigger it. Push and confirm it goes green on a real CI runner (it uses a real dockerized Postgres service container in CI, which is a further, independent verification of item #1 above).

### 4. Deploy
- [ ] Follow [`DEPLOYMENT.md`](DEPLOYMENT.md) for a $0/month hosting setup (Neon Postgres + Render backend + Vercel × 2 frontends).
- [ ] Update `CORS_ORIGINS` and both frontend apps' API base URLs to point at the real deployed domains instead of `localhost`.
- [ ] Re-run the seed script against the production database once (idempotent, safe) so the storefront isn't empty on first visit.

### 5. Security hardening for a public deployment
- [ ] Rotate `JWT_SECRET_KEY` to a real random value — never ship the placeholder from `.env.example`.
- [ ] Change the seeded admin password (`ADMIN_SEED_PASSWORD`) away from the documented default before anyone else can see the deployment.
- [ ] Confirm cookies are actually sent as `Secure` in production — the code already does this correctly (`secure=settings.env != "dev"` in `app/api/v1/auth.py`), just make sure `ENV` is set to something other than `dev` in the deployed environment.
- [ ] Consider moving the rate limiter to a shared Redis-backed store if you deploy more than one backend instance (see `DEVELOPER_MANUAL.md` §8) — the in-memory limiter's counters don't share state across replicas.

### 6. Feature gaps worth knowing about (not blocking, but real gaps)
- [ ] **No email notifications** anywhere — no order confirmation email, no shipping-update email, no password-reset email. Nothing sends email at all in this build.
- [ ] **No password-reset flow** — a locked-out user has no self-service recovery path today.
- [ ] **No guest checkout** — this was a deliberate scope decision made early on (see `PROGRESS.md`/plan history), not an oversight, but worth re-confirming it's still the right call before a real launch.
- [ ] **No product variants** (size/color) — also a deliberate v1 scope decision.
- [ ] **No automated OpenAPI→TypeScript type generation** — `packages/types` is hand-maintained and can silently drift from the backend's actual schemas.

### 7. Nice-to-haves, not required for "complete"
- [ ] Expand the Playwright suite beyond the 3 current smoke flows (e.g. coupon-at-checkout, admin order-status transitions, review moderation) if regressions in those areas become a recurring problem.
- [ ] Add response caching for the catalog endpoints once real traffic patterns exist to justify it (see scaling section of `DEVELOPER_MANUAL.md`).
- [ ] A proper CONTRIBUTING guide / changelog automation — deliberately skipped so far as disproportionate for a solo project; reconsider if this becomes a team project.

## Definition of "fully complete"

This project should be considered **fully complete** once items 1–5 above are checked off. Item 6 is a deliberate, documented set of scope boundaries rather than unfinished work — none of them were ever promised. Item 7 is optional forever.
