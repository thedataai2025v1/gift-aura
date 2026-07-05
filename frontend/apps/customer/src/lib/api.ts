import type {
  Address,
  Cart,
  CategoryTreeNode,
  CouponValidateResponse,
  OrderDetail,
  OrderListItem,
  Page,
  ProductDetail,
  ProductListItem,
  ProductSort,
  RazorpayOrderResponse,
  Review,
  User,
  WishlistItem,
} from "@giftaura/types";

import { apiClient } from "./apiClient";

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export function login(email: string, password: string) {
  return apiClient.post<TokenResponse>("/auth/login", { email, password });
}

export function register(email: string, password: string, full_name: string, phone?: string) {
  return apiClient.post<TokenResponse>("/auth/register", { email, password, full_name, phone });
}

export function logout() {
  return apiClient.post<void>("/auth/logout");
}

export function fetchCurrentUser() {
  return apiClient.get<User>("/auth/me");
}

export function fetchCategories() {
  return apiClient.get<CategoryTreeNode[]>("/categories");
}

export interface ProductListParams {
  category?: string;
  q?: string;
  min_price?: number;
  max_price?: number;
  min_rating?: number;
  tags?: string[];
  featured?: boolean;
  sort?: ProductSort;
  page?: number;
  page_size?: number;
}

export function fetchProducts(params: ProductListParams = {}) {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value === undefined) continue;
    if (Array.isArray(value)) {
      value.forEach((v) => query.append(key, v));
    } else {
      query.set(key, String(value));
    }
  }
  const qs = query.toString();
  return apiClient.get<Page<ProductListItem>>(`/products${qs ? `?${qs}` : ""}`);
}

export function fetchProduct(slug: string) {
  return apiClient.get<ProductDetail>(`/products/${slug}`);
}

export function fetchCart() {
  return apiClient.get<Cart>("/cart");
}

export function addCartItem(product_id: string, quantity = 1) {
  return apiClient.post<Cart>("/cart/items", { product_id, quantity });
}

export function updateCartItem(itemId: string, quantity: number) {
  return apiClient.put<Cart>(`/cart/items/${itemId}`, { quantity });
}

export function removeCartItem(itemId: string) {
  return apiClient.delete<Cart>(`/cart/items/${itemId}`);
}

export function clearCart() {
  return apiClient.delete<void>("/cart");
}

export function fetchAddresses() {
  return apiClient.get<Address[]>("/users/me/addresses");
}

export interface AddressInput {
  first_name: string;
  last_name: string;
  phone: string;
  line1: string;
  line2?: string;
  city: string;
  state: string;
  pincode: string;
  is_default?: boolean;
}

export function createAddress(payload: AddressInput) {
  return apiClient.post<Address>("/users/me/addresses", payload);
}

export function validateCoupon(code: string, subtotal: number) {
  return apiClient.post<CouponValidateResponse>("/coupons/validate", { code, subtotal });
}

export function createRazorpayOrder(address_id: string, coupon_code?: string) {
  return apiClient.post<RazorpayOrderResponse>("/checkout/razorpay-order", { address_id, coupon_code });
}

export interface RazorpayVerifyPayload {
  razorpay_order_id: string;
  razorpay_payment_id: string;
  razorpay_signature: string;
}

export function verifyRazorpayPayment(payload: RazorpayVerifyPayload) {
  return apiClient.post<OrderDetail>("/checkout/razorpay-verify", payload);
}

export function checkoutCod(address_id: string, coupon_code?: string) {
  return apiClient.post<OrderDetail>("/checkout/cod", { address_id, coupon_code });
}

export function fetchMyOrders() {
  return apiClient.get<OrderListItem[]>("/orders");
}

export function fetchOrder(orderNumber: string) {
  return apiClient.get<OrderDetail>(`/orders/${orderNumber}`);
}

export function fetchProductReviews(slug: string) {
  return apiClient.get<Page<Review>>(`/products/${slug}/reviews`);
}

export interface ReviewInput {
  rating: number;
  title?: string;
  body: string;
}

export function createReview(slug: string, payload: ReviewInput) {
  return apiClient.post<Review>(`/products/${slug}/reviews`, payload);
}

export function updateReview(slug: string, reviewId: string, payload: ReviewInput) {
  return apiClient.put<Review>(`/products/${slug}/reviews/${reviewId}`, payload);
}

export function deleteReview(slug: string, reviewId: string) {
  return apiClient.delete<void>(`/products/${slug}/reviews/${reviewId}`);
}

export function fetchWishlist() {
  return apiClient.get<WishlistItem[]>("/wishlist");
}

export function addToWishlist(productId: string) {
  return apiClient.post<WishlistItem>(`/wishlist/${productId}`);
}

export function removeFromWishlist(productId: string) {
  return apiClient.delete<void>(`/wishlist/${productId}`);
}
