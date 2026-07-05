# GiftAura — Build Progress

Living status tracker for this build. Update this file whenever a phase's status changes — it's the source of truth for "where did we leave off," not just chat history.

Full architecture/data-model/phase plan: see `docs/architecture.md` (now includes ER + sequence diagrams) and the plan summary below. Original full plan file (outside this repo): `C:\Users\naray\.claude\plans\snappy-meandering-nest.md`.

## Environment notes (check these first when resuming)

- **Docker Desktop**: still not installed as of the end of Phase 5 — this is the **one remaining gap** in the whole project. Check `docker --version` before assuming `docker-compose up` works.
- **Git**: still not installed on this machine at all. No version control exists yet for this project. Ask before installing.
- **PostgreSQL**: no local install; the real dev DB is meant to come from `docker-compose.yml` once Docker is up.
- All schema/migrations/tests (132 backend tests + 3 Playwright E2E flows) were built and verified against **SQLite** (in-memory for pytest, throwaway on-disk for Playwright's `e2e_server.py`) because Postgres was never available in this environment. Models are written to be portable (generic `Uuid`, `native_enum=False` enums, `func.now()` defaults, generic `JSON` column) so the same Alembic migrations *should* apply cleanly to real Postgres — **but this has never actually been run against real Postgres**. Do that first once Docker is available:
  ```powershell
  docker compose up -d db
  cd backend; .\.venv\Scripts\alembic upgrade head
  .\.venv\Scripts\python -m app.seed.seed
  # then spot-check a few flows against the real DB — pytest itself will keep using SQLite regardless (tests/conftest.py)
  ```
- **Razorpay test keys**: `.env` still has placeholders. `/checkout/razorpay-order` will fail against the real API until real test-mode keys are filled in. Everything else works without them. The real Razorpay Checkout.js browser popup has never been clicked through — covered by mocked-signature backend tests + a note in the architecture doc, not a live run.
- **razorpay SDK gotcha**: `setuptools<81` pinned in `requirements.txt` (SDK imports `pkg_resources` at runtime, removed in newer setuptools).
- **Seeded admin login** (verified via real HTTP and Playwright): `admin@giftaura.in` / password from `ADMIN_SEED_PASSWORD` env var if set, else the dev default in `app/seed/seed.py` (`GiftAura@Admin123`).
- **S3 storage backend**: implemented (`app/services/media_service.py::S3Storage`, boto3-based) and unit-tested with a mocked client — never exercised against a real bucket (no AWS credentials available here). Swap in via `MEDIA_BACKEND=s3` + the `S3_*` env vars.

## Phase status

| Phase | Scope | Status |
|---|---|---|
| 0 | Backend FastAPI skeleton, docker-compose, Alembic init, frontend pnpm monorepo (2 Vite apps), Tailwind brand tokens, CI skeleton | ✅ Done, verified |
| 1 | Auth (JWT access + httpOnly-cookie refresh) + read-only catalog (categories/products), seed data, backend pytest suite, customer-facing pages | ✅ Done, verified |
| 2 | Cart, checkout, Razorpay (test mode) + COD payments, coupons | ✅ Done, verified (COD end-to-end incl. real HTTP smoke test; Razorpay via mocked-signature tests) |
| 3 | Admin dashboard app: product/category/order/coupon/customer management, analytics | ✅ Done, verified (full real-HTTP smoke test incl. role-gating) |
| 4 | Reviews, wishlist, static pages, visual polish pass against mockups | ✅ Done, verified (full real-HTTP smoke test incl. rating-aggregate recomputation) |
| 5 | Test gaps, Playwright E2E smokes, docs finalization, prod-like hardening | ✅ Done, verified — **see caveat**: real-Postgres verification is the only piece that could not be completed, since Docker was never installed in this environment |

**The project is functionally complete across all 5 planned phases.** The single open item, tracked above, is running the existing Alembic migrations against a real PostgreSQL instance once Docker Desktop is available — the code is written to be portable and there's no reason to expect it won't work, but "should work" and "verified working" are different claims, and only the latter has been earned for SQLite so far.

## What exists right now

**Backend** (`backend/`, FastAPI + SQLAlchemy 2.0 async + Alembic):
- Models: `User`, `RefreshToken`, `Address`, `Category` (self-referential tree), `Product`, `ProductImage`, `Tag`/`product_tags`, `Cart`/`CartItem`, `Order`/`OrderItem`/`OrderStatusHistory`, `Payment`, `Coupon`/`CouponRedemption`, `Review`, `WishlistItem`.
- Customer-facing endpoints under `/api/v1`: `auth/*`, `users/me` (+ addresses), `categories`, `products` (+ nested `products/{slug}/reviews`), `tags`, `cart`, `coupons/validate`, `checkout/*`, `orders`, `wishlist`.
- **Admin endpoints**, all under `/api/v1/admin/*`, gated by `require_role(UserRole.ADMIN, UserRole.STAFF)`: `admin/products` (+ image upload/primary/delete), `admin/categories`, `admin/orders` (+ status transitions), `admin/coupons`, `admin/customers`, `admin/analytics/summary`, `admin/reviews` (moderation).
- Auth: JWT access token (15 min) + refresh token in httpOnly cookie (30 day), rotated on every refresh, revocable (logout). Same login endpoint serves both apps.
- Checkout: order created `pending` before payment; Razorpay confirms via HMAC-verified `/checkout/razorpay-verify` (not a real webhook); COD confirms immediately. Confirmation decrements stock, clears cart, records coupon redemption. Admin cancellation of a confirmed/processing order restocks; cancelling a still-`pending` order is correctly a no-op on stock.
- Reviews: one per user per product (DB unique constraint), `is_verified_purchase` derived (informational, doesn't gate creation), `Product.avg_rating`/`rating_count` recomputed from *approved* reviews on every create/update/delete/moderate.
- **Phase 5 additions**:
  - `app/core/rate_limit.py` — `slowapi` limiter, 20/minute per IP on `/auth/register` + `/auth/login`, with a `limiter.reset()` autouse test fixture so the 132-test suite doesn't trip its own rate limits.
  - `app/services/media_service.py::S3Storage` — boto3-based, behind the same `StorageBackend` interface as `LocalStorage`.
  - `app/middleware/security_headers.py` — `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` on every response.
  - **A real path-traversal vulnerability found and fixed**: the admin image-upload endpoint derived the file extension from the client-supplied filename via `filename.rsplit(".", 1)[-1]` — if the filename contained *no dot at all*, this returned the entire filename unchanged, so a filename like `../../../../etc/passwd` would flow straight into the storage path. Fixed by deriving the extension from a server-side content-type allowlist (`ALLOWED_IMAGE_CONTENT_TYPES`) instead of ever trusting client input for that purpose, plus a defense-in-depth check in `LocalStorage.save` that rejects any resolved path escaping its base directory. Covered by three regression tests (disallowed content-type, oversized file, and the exact traversal-filename payload).
- `app/seed/seed.py` — idempotent: 6 categories, 25 products, 8 tags, `GIFT10` coupon, one admin user.
- Logging: every process start writes a fresh timestamped file to `backend/logs/giftaura_<timestamp>.log`. Access log middleware logs every request.
- Tests: `backend/tests/` — **132 tests** (up from 111), covering every module plus Phase 5 additions (rate limiting, S3 storage w/ mocked boto3 client, security headers, the path-traversal fix, coupon `usage_limit_total`, refresh-token-reuse-after-rotation, malformed/wrong-token-type JWT handling, pagination edge cases, cancel-pending-order-no-restock). Always run against in-memory SQLite, decoupled from `DATABASE_URL`.
- Alembic migrations: `5dd1649f7289_initial_schema.py`, `e3ec9bf0d25c_cart_order_payment_coupon.py`, `1d0ca9cf9286_reviews_and_wishlist.py`. No new migration in Phase 5 (no schema changes). All generated/applied against scratch SQLite DBs; **still not run against real Postgres**.

**Bugs found and fixed across the whole build** (worth knowing about if similar patterns show up in future work):
1. Custom `RequestValidationError` handler crashed with `TypeError: Object of type ValueError is not JSON serializable` — pydantic's `ctx` dict in validator errors can hold a raw exception object. Fixed via `fastapi.encoders.jsonable_encoder(...)`.
2. `TypeError: can't compare offset-naive and offset-aware datetimes` — SQLite silently drops tzinfo on read even for `DateTime(timezone=True)` columns. Fixed with `ensure_utc()` (`app/core/time.py`).
3. `Category` tree serialization crashed with `MissingGreenlet` — self-referential relationships need `join_depth=N` to eager-load more than one level.
4. **Identity-map staleness with `expire_on_commit=False`**: re-querying a relationship collection already loaded on an identity-mapped object doesn't refresh it after a commit within the same session. Fix: scoped `db.expire(obj, ["relationship_name"])` after commit, never a blanket `db.expire_all()`. Recurred through Phase 3, didn't recur in Phase 4 (lesson applied proactively), and didn't come up in Phase 5 either.
5. `AdminProductRead` initially didn't expose `is_active` — caught by a real test before shipping.
6. razorpay SDK needs `setuptools<81` pinned.
7. Frontend auth gap: neither app restored a session from the httpOnly refresh cookie on page load. Fixed with `useBootstrapAuth()` in both apps.
8. **Path-traversal vulnerability in the admin image-upload endpoint** (Phase 5, see above) — the most serious finding of the whole build, caught during a deliberate security review pass rather than by accident. Worth remembering: *any* time a file extension, path segment, or filename is derived from client input, it needs an explicit allowlist, not just "take whatever's after the last dot."

**Frontend** (`frontend/`, pnpm monorepo):
- `apps/customer` (5173): Home, Category listing, Product detail (+ reviews + wishlist), Login, Register, Cart, Checkout, Order confirmation, Order history, Wishlist, static pages (About/Contact/Privacy/Refund/Terms).
- `apps/admin` (5174): Dashboard, Products/ProductForm (+ image upload), Categories, Orders/OrderDetail, Coupons, Customers/CustomerDetail, Reviews (moderation).
- `packages/api-client`, `packages/types`: shared typed API client and TS types across both apps.
- **Phase 5 additions**:
  - Fixed a real accessibility gap found while writing E2E tests: form `Field`/label components in `ProductForm.tsx`, `Login.tsx` (both apps), and `Register.tsx` rendered plain `<div>`s as labels with no `htmlFor`/`id` association — meaning screen readers couldn't connect a label to its input, and `page.getByLabel(...)` couldn't find them either. Fixed with proper `<label htmlFor>` + matching `id` pairs everywhere a spec needed it (and a few more for consistency).
  - `frontend/e2e/` — new Playwright workspace member. `playwright.config.ts` runs a 3-entry `webServer` array (backend via `backend/e2e_server.py`, customer dev server, admin dev server) so `pnpm test` is a single command that stands up everything from scratch against a freshly seeded throwaway SQLite DB. Two projects (`customer` baseURL :5173, `admin` baseURL :5174).
  - `backend/e2e_server.py` — deletes any old throwaway DB, runs `alembic upgrade head` + the seed script, then serves on port 8000 (same port the dev proxies already point to, so no proxy config needed just for tests). Lives at the backend root, not inside `app/`, because putting it inside the `app` package broke `uvicorn.run("app.main:app")`'s import resolution (script's own directory becomes `sys.path[0]`, so `app.main` wasn't found when the script itself lived inside `app/`) — real bug, fixed by relocating rather than hacking `sys.path`.
  - Three E2E specs, **all passing in real Chromium against real dev servers**: `tests/customer/browse-cart-checkout.spec.ts` (register → browse → add to cart → COD checkout → confirmation), `tests/customer/login-wishlist.spec.ts` (register → add to wishlist → verify on wishlist page), `tests/admin/product-crud.spec.ts` (admin login with the seeded account → create a product → verify it's live via the customer-facing public API, a genuine cross-app check).
- Not yet done: real-browser Razorpay payment run, real-Postgres verification (both blocked on external factors, not code — see Environment notes).

## How to resume

1. Check environment notes above (Docker/Postgres/git/Razorpay keys) — install/fill in whatever's missing.
2. `cd backend; .\.venv\Scripts\pytest` — should show `132 passed`.
3. `cd frontend; pnpm install` then `pnpm dev:customer` / `pnpm dev:admin`.
4. `cd frontend/e2e; pnpm test` — should show `3 passed` (installs its own Chromium via `pnpm exec playwright install chromium` the first time).
5. **If Docker becomes available**: this is the one thing left. `docker compose up -d db`, run the Alembic migrations and seed script against it, and spot-check a handful of flows (register, browse, checkout, admin login) against the real Postgres-backed API instead of SQLite. If that all works cleanly, the project has nothing else outstanding from the original 5-phase plan.
6. Otherwise: the project is feature-complete and demoable as-is. Reasonable next steps beyond the original plan (not required, just options) would be things like a CI pipeline actually running on a real host, production deployment configuration, or expanding the Playwright suite — but none of that was asked for.
