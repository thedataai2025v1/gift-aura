# GiftAura — User Manual

This guide covers how to *use* GiftAura — both the customer-facing storefront and the admin back-office. For how to install, run, or modify the code, see [`DEVELOPER_MANUAL.md`](DEVELOPER_MANUAL.md) instead.

---

## Part 1 — Shopping on GiftAura (Customer Guide)

The storefront runs at **http://localhost:5173** in local development (a real deployment will have its own domain — see [`DEPLOYMENT.md`](DEPLOYMENT.md)).

### 1.1 Creating an account

1. Click **Login** in the top-right of any page, then **Create an account**.
2. Enter your full name, email, and a password (minimum 8 characters).
3. You're immediately signed in after registering — no email verification step exists in this build.

Already have an account? Use **Login** with your email and password instead.

> Your session survives a page refresh: the app silently checks for a valid login on load, so you won't be logged out just by reloading the browser. You will be logged out if you explicitly click **Logout** or after the underlying session expires (30 days of inactivity).

### 1.2 Browsing for gifts

- The **homepage** shows a hero banner, a **Shop by category** grid (Birthday, Anniversary, Wedding, Festival, Personalized, Corporate gifts), a first-order coupon banner, and a **Top gifts this week** section.
- Click any category tile, or use the top navigation bar, to open a **category page**. From there you can:
  - Filter by **price range** (slider).
  - Sort by **Popular**, **Price: low to high**, **Price: high to low**, or **Newest**.
  - Click **Add to cart** directly from a product card, or click through to the full product page.

### 1.3 Product details

Each product page shows:
- An image gallery (thumbnails + a larger main image).
- Price, and if discounted, the original price and percentage off.
- Tag chips (e.g. "Gift wrapped", "Free delivery").
- A quantity selector, **Add to cart**, and **Add to wishlist** buttons.
- Delivery information (free delivery threshold, estimated delivery window, return policy).
- **Customer reviews** — see [§1.7](#17-writing-a-review) below.

### 1.4 Wishlist

Click **Add to wishlist** on any product page (you must be logged in). View your saved items anytime via the **Wishlist** link in the header. Remove an item from the Wishlist page with its **Remove** button.

### 1.5 Cart & checkout

1. Open **Cart** from the header to review items, adjust quantities, or remove items.
2. Click **Proceed to checkout**. (Checkout requires being logged in — you'll be redirected to log in first if needed.)
3. **Delivery address**: pick a saved address, or fill in the form to add a new one (name, phone, address line, city, state, PIN code).
4. **Coupon code** (optional): enter a code (e.g. `GIFT10` for 10% off orders above ₹499, seeded by default) and click **Apply**. The discount is validated live and shown in the order summary.
5. **Payment method**:
   - **UPI / Cards** — powered by Razorpay (test mode in this build). A payment popup opens; on success, GiftAura verifies the payment and confirms your order.
   - **Cash on delivery** — the order is confirmed immediately, payable when it arrives.
6. Click **Place order**. You'll land on an **order confirmation** page showing your order number and a summary.

### 1.6 Order history

Visit **Account → My orders** (or `/account/orders`) to see every order you've placed, its current status (Pending → Confirmed → Processing → Shipped → Delivered, or Cancelled/Refunded), and the total paid. Click any order to see its full detail and status timeline.

### 1.7 Writing a review

On any product page, scroll to **Customer reviews**:
- If you haven't reviewed that product yet, you'll see a **Write a review** form — pick a star rating, an optional title, and your review text, then **Submit review**.
- If you've already reviewed it, you'll see your review with **Edit** / **Delete** options instead.
- Reviews placed after actually receiving that product in a real order are marked **Verified purchase** automatically — you don't need to do anything extra for this.
- New reviews appear immediately (reviews are auto-approved), but GiftAura's admin team can hide inappropriate reviews — see [§2.7](#27-moderating-reviews).

### 1.8 Other pages

The footer links to **About us**, **Contact us**, **Privacy policy**, **Refund policy**, and **Terms & conditions**.

---

## Part 2 — Running the store (Admin/Staff Guide)

The admin back-office runs at **http://localhost:5174** and is a completely separate application from the storefront — nothing here is reachable from the customer-facing site.

### 2.1 Logging in

Admin and staff accounts use the **same login form as customers** underneath, but the admin app rejects any account that isn't role `admin` or `staff` after login. A seeded admin account is created automatically the first time you run the seed script:

- **Email**: `admin@giftaura.in`
- **Password**: the value of the `ADMIN_SEED_PASSWORD` environment variable if you set one, otherwise `GiftAura@Admin123` (the built-in dev default — **change this before any real deployment**).

There are two roles: **Admin** and **Staff**. Both currently have identical access to every admin screen; the distinction exists so a future version could restrict Staff from sensitive areas (e.g. coupon creation) without a code change — see the role check in `require_role(...)` calls throughout the backend.

### 2.2 Dashboard

The landing page after login shows:
- Today's order count and revenue.
- Total customers and total products.
- A 7-day revenue bar chart.
- A **low stock** list (products with fewer than 10 units left).
- A **recent orders** list.

### 2.3 Managing products

**Products** in the sidebar shows every product (active and inactive) with search by name.

- **+ New product** opens a blank form: name, SKU, category, description, price, compare-at price (optional, shown as a strikethrough), stock quantity, Active/Featured toggles, and a tag picker.
- Click **Save product** to create it — you're taken to its edit page, where an **Images** section appears.
- **Uploading images**: choose a file (JPEG, PNG, WebP, or GIF only, max 5MB) — it's added to the gallery. Use **Set primary** to choose which image shows on listing pages, and **Delete** to remove one.
- Toggling **Active** off hides a product from the storefront without deleting it (order history referencing it is unaffected either way).
- **Delete product** permanently removes it — existing orders keep a snapshot of the product name/price, so past order history is never affected by deleting a product.

### 2.4 Managing categories

**Categories** shows a flat list (including inactive ones). Create or edit a category with a name, icon (a Tabler icon name, e.g. `ti-cake` — see the existing categories for examples), a brand color, description, and sort order. Toggle **Active/Inactive** to hide a category from the storefront nav without deleting it.

### 2.5 Managing orders

**Orders** lists every order across all customers, with a status filter and customer name/email shown inline. Click an order to see full details: items, shipping address, payment method/status, and a status timeline.

**Changing status**: only the valid next steps are offered as buttons (the system won't let you skip states or move backwards):

```
pending → confirmed → processing → shipped → delivered
                 ↘         ↘           ↘
                  cancelled (from pending/confirmed/processing/shipped)
                                              delivered → refunded
```

- Cancelling a **confirmed** or **processing** order automatically restocks the items.
- Cancelling a still-**pending** order (payment never completed) doesn't touch stock, since nothing was reserved yet.
- You can add an optional note with any status change (e.g. "Customer requested cancellation") — it's recorded in the order's history timeline.

### 2.6 Managing coupons

**Coupons** lets you create percent-off or flat-amount-off codes with a minimum order value, an optional maximum discount cap (for percent coupons), a validity window (start/end date), and usage limits (total redemptions across all customers, and/or per individual customer). Toggle **Active/Inactive** to pause a coupon without deleting its redemption history.

### 2.7 Moderating reviews

**Reviews** shows every review site-wide, filterable to **All / Approved only / Pending or rejected only**. Each review shows the product, reviewer, star rating, and text.

- **Approve** / **Reject** toggles whether a review is visible on the storefront. Rejecting a review immediately recalculates that product's average rating and review count to exclude it.
- **Delete** permanently removes a review (also recalculates the rating).

### 2.8 Managing customers

**Customers** lists every registered shopper (not admin/staff accounts) with a search box and order count per customer. Click through to a customer's detail page to see their saved addresses and full order history.

---

## Getting help

- For setup/technical issues, see [`DEVELOPER_MANUAL.md`](DEVELOPER_MANUAL.md).
- For what's left before this is considered fully production-ready, see [`COMPLETION_CHECKLIST.md`](COMPLETION_CHECKLIST.md).
- For how to deploy this for real (at zero hosting cost), see [`DEPLOYMENT.md`](DEPLOYMENT.md).
