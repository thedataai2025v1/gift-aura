# GiftAura — Architecture

## Overview

GiftAura is a two-frontend, one-backend e-commerce system:

```
                    ┌─────────────────────┐
                    │   apps/customer      │  Vite+React+TS+Tailwind
                    │   (storefront, 5173) │
                    └──────────┬───────────┘
                               │ REST (JSON) + JWT
┌─────────────────────┐       │       ┌──────────────────────┐
│   apps/admin         │──────┼───────│   packages/api-client │
│   (back office, 5174)│      │       │   packages/types      │
└──────────┬───────────┘       │       └──────────────────────┘
           │ REST (JSON) + JWT │
           └───────────────────┴──────────────► FastAPI backend (8000)
                                                        │
                                                        ▼
                                                PostgreSQL (5432)
```

The customer and admin apps are **separate Vite projects** in a pnpm workspace — no admin code ships to the public storefront origin. Both depend on the shared `@giftaura/api-client` (typed fetch wrapper, 401→refresh handling) and `@giftaura/types` (TS types).

## Backend

FastAPI (async) + SQLAlchemy 2.0 + Alembic, feature-folder layout under `backend/app/`:

- `api/v1/*` — customer-facing routers (auth, categories, products + nested reviews, tags, cart, checkout, orders, coupons, wishlist, users)
- `api/v1/admin/*` — staff/admin-only routers (products, categories, orders, coupons, customers, analytics, reviews), gated by `require_role(UserRole.ADMIN, UserRole.STAFF)`
- `services/*` — business logic kept out of routers (`payment_service` wraps Razorpay, `order_service` owns order-state transitions and the allowed-status-transition state machine, `review_service` owns rating-aggregate recomputation, `media_service` owns the storage backend + upload validation)
- `models/*` / `schemas/*` — SQLAlchemy models and mirrored Pydantic schemas, one file per entity
- `core/rate_limit.py` — a shared `slowapi.Limiter` applied to `/auth/register` and `/auth/login` (20/minute per IP)

## Data model (ER diagram)

```mermaid
erDiagram
    User ||--o{ Address : has
    User ||--o{ RefreshToken : has
    User ||--o| Cart : has
    User ||--o{ Order : places
    User ||--o{ Review : writes
    User ||--o{ WishlistItem : saves

    Category ||--o{ Category : "parent of"
    Category ||--o{ Product : contains

    Product ||--o{ ProductImage : has
    Product }o--o{ Tag : tagged_with
    Product ||--o{ Review : receives
    Product ||--o{ CartItem : "referenced by"
    Product ||--o{ OrderItem : "referenced by"
    Product ||--o{ WishlistItem : "saved as"

    Cart ||--o{ CartItem : contains

    Order ||--o{ OrderItem : contains
    Order ||--o{ OrderStatusHistory : logs
    Order ||--o{ Payment : has
    Order }o--o| Coupon : "applied coupon"

    Coupon ||--o{ CouponRedemption : redeemed_via

    User {
        uuid id PK
        string email UK
        string password_hash
        enum role
    }
    Product {
        uuid id PK
        uuid category_id FK
        string slug UK
        string sku UK
        numeric base_price
        int stock_quantity
        numeric avg_rating
        int rating_count
    }
    Order {
        uuid id PK
        string order_number UK
        uuid user_id FK
        enum status
        enum payment_method
        enum payment_status
        numeric total_amount
    }
    Review {
        uuid id PK
        uuid product_id FK
        uuid user_id FK
        uuid order_item_id FK "nullable, verified-purchase"
        int rating "1-5, DB check constraint"
        bool is_approved
    }
```

Unique constraints worth calling out: `Review(product_id, user_id)` — one review per user per product; `WishlistItem(user_id, product_id)`; `CartItem(cart_id, product_id)`.

## Payments

```mermaid
sequenceDiagram
    participant C as Customer browser
    participant API as FastAPI backend
    participant RZP as Razorpay

    Note over C,API: Razorpay (test mode) path
    C->>API: POST /checkout/razorpay-order {address_id, coupon_code}
    API->>API: create Order (status=pending, payment_status=pending)
    API->>RZP: orders.create(amount, currency, receipt=order_number)
    RZP-->>API: razorpay_order_id
    API->>API: create Payment row (status=created)
    API-->>C: {razorpay_order_id, razorpay_key_id, amount_paise}
    C->>RZP: Razorpay Checkout.js modal (card/UPI entry)
    RZP-->>C: razorpay_payment_id, razorpay_signature
    C->>API: POST /checkout/razorpay-verify {order_id, payment_id, signature}
    API->>API: HMAC-SHA256 verify signature (never a real inbound webhook — no public URL in local dev)
    API->>API: confirm_order(): decrement stock, clear cart, record coupon redemption
    API-->>C: OrderDetail (status=confirmed, payment_status=paid)

    Note over C,API: Cash on delivery path
    C->>API: POST /checkout/cod {address_id, coupon_code}
    API->>API: create Order (status=pending) then confirm_order() immediately
    API-->>C: OrderDetail (status=confirmed, payment_status=pending)
```

Order rows are always created `pending` first (never only after payment succeeds), so abandoned/failed Razorpay attempts stay visible to admins instead of vanishing. Admin cancellation of a `confirmed`/`processing` order restocks the products (see `order_service.ALLOWED_STATUS_TRANSITIONS`); cancelling a still-`pending` order is a no-op on stock since it was never decremented.

## Auth

```mermaid
sequenceDiagram
    participant C as Browser (Zustand, in-memory token)
    participant API as FastAPI backend

    C->>API: POST /auth/login {email, password}
    API-->>C: access_token (body, 15min) + refresh_token (httpOnly cookie, 30d, path=/api/v1/auth)
    Note over C: access_token kept in memory only — never localStorage

    C->>API: GET /api/v1/... (Authorization: Bearer access_token)
    API-->>C: 401 (access token expired)
    C->>API: POST /auth/refresh (cookie sent automatically)
    API->>API: rotate: revoke old refresh token, issue new access+refresh
    API-->>C: new access_token + new refresh_token cookie
    C->>API: retry original request with new access_token
```

The API client's `onUnauthorized` hook transparently performs this refresh-and-retry once per request. Both frontend apps also call `/auth/refresh` once on page load (`useBootstrapAuth`) to restore a session from the cookie after a browser refresh, since the in-memory access token doesn't survive a reload.

## Storage

Product images go through a `StorageBackend` interface (`services/media_service.py`) with a `LocalStorage` implementation (served via FastAPI `StaticFiles`) and an `S3Storage` implementation (boto3), swappable via the `MEDIA_BACKEND` env var without touching route code. Uploads are validated against an explicit content-type allowlist (`image/jpeg`, `image/png`, `image/webp`, `image/gif`) and a 5MB size cap before the file extension is derived — **never from the client-supplied filename** (an earlier version did this and was vulnerable to path traversal via a filename with no dot, e.g. `../../../etc/passwd`; caught during the Phase 5 security review, fixed, and covered by regression tests). `LocalStorage.save` also independently verifies the resolved write path stays inside its configured base directory as defense in depth.

## Security posture

- **CORS**: explicit origin allowlist via `CORS_ORIGINS` env var (no wildcard); must be updated with real prod domains before deployment.
- **Rate limiting**: `slowapi`, 20/minute per IP on `/auth/register` and `/auth/login`.
- **Passwords**: bcrypt via passlib, never logged or returned in any response.
- **CSRF**: the only cookie is the httpOnly refresh token, scoped to `/api/v1/auth` with `SameSite=Lax` — not sent on cross-site POST requests, limiting CSRF exposure on the one cookie-authenticated endpoint.
- **SQL injection**: all queries go through SQLAlchemy's Core/ORM query builder with parameter binding; no raw string interpolation into SQL anywhere in the codebase.
- **XSS**: no `dangerouslySetInnerHTML`/`innerHTML`/`eval` usage in either frontend app (verified via grep, Phase 5 review).
- **File uploads**: content-type allowlist + size cap + safe server-generated filenames (see Storage above).
- **Security headers**: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin` on every response.

## Portability notes (SQLite dev/test vs. Postgres prod)

Models use generic SQLAlchemy types on purpose so the same code and Alembic migrations work against both SQLite (used for the pytest suite and for scratch verification when Postgres isn't available) and PostgreSQL (the real target): `Uuid` primary keys (not Postgres-only `UUID`), `Enum(..., native_enum=False)` (stored as `VARCHAR` + `CHECK` on both, avoids Postgres's painful "add value to enum type" migrations later), and `func.now()` server defaults. One gotcha this surfaced: SQLite silently drops tzinfo on read even for `DateTime(timezone=True)` columns, while Postgres preserves it — see `app/core/time.py`'s `ensure_utc()` helper, used anywhere a DB-read datetime is compared against `datetime.now(timezone.utc)`.

## Testing

- **Backend**: pytest + httpx `AsyncClient` against an in-memory SQLite DB recreated per test (`tests/conftest.py`), decoupled from `DATABASE_URL`. 130+ tests covering every router, service, and cross-cutting concern (auth, role-gating, rate limiting, path-traversal/upload validation, identity-map staleness regressions).
- **E2E**: Playwright (`frontend/e2e/`) drives real Chromium against real `pnpm dev` servers + a real (throwaway, freshly seeded) SQLite-backed API instance — no mocking. Three smoke flows: browse→cart→COD checkout→confirmation, login→wishlist, and admin login→create product→verify it's live on the customer storefront via the public API.

## Status

See [`docs/PROGRESS.md`](PROGRESS.md) for current phase-by-phase status, [`docs/COMPLETION_CHECKLIST.md`](COMPLETION_CHECKLIST.md) for what's left before a real production launch, and [`docs/DEVELOPER_MANUAL.md`](DEVELOPER_MANUAL.md) for day-to-day development workflow and a scaling guide.
