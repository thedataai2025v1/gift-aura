// Shared TypeScript types for the GiftAura customer + admin apps.
//
// Hand-mirrored from the backend's Pydantic schemas (snake_case, matching the
// JSON wire format exactly — no camelCase transform layer). Once the backend
// stabilizes further, this file can be regenerated from FastAPI's OpenAPI
// schema via `openapi-typescript` so the frontend and backend can't drift.

export type Role = "customer" | "staff" | "admin";

export interface ApiErrorResponse {
  error: {
    code: string;
    message: string;
    details?: unknown;
  };
}

export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface User {
  id: string;
  email: string;
  phone: string | null;
  full_name: string;
  role: Role;
  is_active: boolean;
  created_at: string;
}

export interface Address {
  id: string;
  first_name: string;
  last_name: string;
  phone: string;
  line1: string;
  line2: string | null;
  city: string;
  state: string;
  pincode: string;
  country: string;
  is_default: boolean;
}

export interface Category {
  id: string;
  parent_id: string | null;
  name: string;
  slug: string;
  icon: string;
  color_hex: string;
  description: string | null;
  sort_order: number;
  is_active: boolean;
}

export interface CategoryTreeNode extends Category {
  children: CategoryTreeNode[];
}

export interface Tag {
  id: string;
  name: string;
  slug: string;
}

export interface ProductImage {
  id: string;
  url: string;
  alt_text: string | null;
  sort_order: number;
  is_primary: boolean;
}

export interface ProductListItem {
  id: string;
  name: string;
  slug: string;
  base_price: number;
  compare_at_price: number | null;
  currency: string;
  stock_quantity: number;
  is_featured: boolean;
  avg_rating: number;
  rating_count: number;
  primary_image: ProductImage | null;
}

export interface ProductDetail extends ProductListItem {
  sku: string;
  description: string;
  category: Category;
  images: ProductImage[];
  tags: Tag[];
  created_at: string;
}

export type ProductSort = "popular" | "price_asc" | "price_desc" | "newest";

export interface CartItem {
  id: string;
  product: ProductListItem;
  quantity: number;
  unit_price_snapshot: number;
  line_total: number;
}

export interface Cart {
  id: string;
  items: CartItem[];
  subtotal: number;
}

export type OrderStatus =
  | "pending"
  | "confirmed"
  | "processing"
  | "shipped"
  | "delivered"
  | "cancelled"
  | "refunded";

export type PaymentMethod = "razorpay" | "cod";
export type PaymentStatus = "pending" | "paid" | "failed" | "refunded";
export type DiscountType = "percent" | "flat";

export interface OrderItem {
  id: string;
  product_id: string | null;
  product_name_snapshot: string;
  unit_price: number;
  quantity: number;
  line_total: number;
}

export interface OrderStatusHistoryEntry {
  status: OrderStatus;
  changed_at: string;
  note: string | null;
}

export interface OrderListItem {
  id: string;
  order_number: string;
  status: OrderStatus;
  payment_method: PaymentMethod;
  payment_status: PaymentStatus;
  total_amount: number;
  placed_at: string;
}

export interface OrderDetail extends OrderListItem {
  ship_first_name: string;
  ship_last_name: string;
  ship_phone: string;
  ship_line1: string;
  ship_line2: string | null;
  ship_city: string;
  ship_state: string;
  ship_pincode: string;
  ship_country: string;
  subtotal: number;
  shipping_fee: number;
  discount_amount: number;
  items: OrderItem[];
  status_history: OrderStatusHistoryEntry[];
}

export interface CouponValidateResponse {
  code: string;
  discount_type: DiscountType;
  discount_value: number;
  discount_amount: number;
}

export interface RazorpayOrderResponse {
  order_number: string;
  razorpay_order_id: string;
  razorpay_key_id: string;
  amount_paise: number;
  currency: string;
}

export interface Review {
  id: string;
  product_id: string;
  user_id: string;
  reviewer_name: string;
  rating: number;
  title: string | null;
  body: string;
  is_verified_purchase: boolean;
  is_approved: boolean;
  created_at: string;
}

export interface WishlistItem {
  id: string;
  product: ProductListItem;
  created_at: string;
}

// --- Admin-only types ---

export interface AdminProduct extends ProductDetail {
  is_active: boolean;
}

export interface AdminProductInput {
  category_id: string;
  name: string;
  slug?: string;
  sku: string;
  description: string;
  base_price: number;
  compare_at_price?: number | null;
  stock_quantity?: number;
  is_active?: boolean;
  is_featured?: boolean;
  tag_ids?: string[];
}

export interface AdminOrderListItem extends OrderListItem {
  customer_email: string;
  customer_name: string;
}

export interface AdminOrderDetail extends OrderDetail {
  customer_email: string;
  customer_name: string;
}

export interface AdminCoupon {
  id: string;
  code: string;
  description: string | null;
  discount_type: DiscountType;
  discount_value: number;
  min_order_value: number;
  max_discount_amount: number | null;
  usage_limit_total: number | null;
  usage_limit_per_user: number | null;
  valid_from: string;
  valid_until: string;
  is_active: boolean;
}

export interface AdminCouponInput {
  code: string;
  description?: string;
  discount_type: DiscountType;
  discount_value: number;
  min_order_value?: number;
  max_discount_amount?: number | null;
  usage_limit_total?: number | null;
  usage_limit_per_user?: number | null;
  valid_from: string;
  valid_until: string;
  is_active?: boolean;
}

export interface AdminCustomerListItem {
  id: string;
  email: string;
  full_name: string;
  phone: string | null;
  is_active: boolean;
  created_at: string;
  order_count: number;
}

export interface AdminCustomerDetail extends AdminCustomerListItem {
  addresses: Address[];
  orders: OrderListItem[];
}

export interface DailySales {
  date: string;
  orders: number;
  revenue: number;
}

export interface LowStockProduct {
  id: string;
  name: string;
  slug: string;
  stock_quantity: number;
}

export interface AnalyticsSummary {
  today_orders_count: number;
  today_revenue: number;
  total_customers: number;
  total_products: number;
  last_7_days: DailySales[];
  low_stock_products: LowStockProduct[];
  recent_orders: AdminOrderListItem[];
}

export interface AdminReview extends Review {
  product_name: string;
  product_slug: string;
}
