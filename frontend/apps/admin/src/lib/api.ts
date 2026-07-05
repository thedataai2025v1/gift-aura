import type {
  AdminCoupon,
  AdminCouponInput,
  AdminCustomerDetail,
  AdminCustomerListItem,
  AdminOrderDetail,
  AdminOrderListItem,
  AdminProduct,
  AdminProductInput,
  AdminReview,
  AnalyticsSummary,
  Category,
  OrderStatus,
  Page,
  Tag,
  User,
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

export function logout() {
  return apiClient.post<void>("/auth/logout");
}

export function fetchCurrentUser() {
  return apiClient.get<User>("/auth/me");
}

function toQueryString(params: Record<string, string | number | boolean | undefined>): string {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined) query.set(key, String(value));
  }
  const qs = query.toString();
  return qs ? `?${qs}` : "";
}

// Products
export function fetchAdminProducts(params: { q?: string; page?: number; page_size?: number } = {}) {
  return apiClient.get<Page<AdminProduct>>(`/admin/products${toQueryString(params)}`);
}

export function fetchAdminProduct(id: string) {
  return apiClient.get<AdminProduct>(`/admin/products/${id}`);
}

export function createAdminProduct(payload: AdminProductInput) {
  return apiClient.post<AdminProduct>("/admin/products", payload);
}

export function updateAdminProduct(id: string, payload: Partial<AdminProductInput>) {
  return apiClient.put<AdminProduct>(`/admin/products/${id}`, payload);
}

export function deleteAdminProduct(id: string) {
  return apiClient.delete<void>(`/admin/products/${id}`);
}

export async function uploadProductImage(productId: string, file: File): Promise<AdminProduct> {
  const formData = new FormData();
  formData.append("file", file);
  const response = await fetch(`/api/v1/admin/products/${productId}/images`, {
    method: "POST",
    body: formData,
    credentials: "include",
  });
  if (!response.ok) throw new Error("Image upload failed");
  return response.json();
}

export function deleteProductImage(productId: string, imageId: string) {
  return apiClient.delete<AdminProduct>(`/admin/products/${productId}/images/${imageId}`);
}

export function setPrimaryProductImage(productId: string, imageId: string) {
  return apiClient.put<AdminProduct>(`/admin/products/${productId}/images/${imageId}/primary`);
}

export function fetchTags() {
  return apiClient.get<Tag[]>("/tags");
}

// Categories
export function fetchAdminCategories() {
  return apiClient.get<Category[]>("/admin/categories");
}

export interface CategoryInput {
  parent_id?: string | null;
  name: string;
  slug?: string;
  icon: string;
  color_hex: string;
  description?: string;
  sort_order?: number;
  is_active?: boolean;
}

export function createAdminCategory(payload: CategoryInput) {
  return apiClient.post<Category>("/admin/categories", payload);
}

export function updateAdminCategory(id: string, payload: Partial<CategoryInput>) {
  return apiClient.put<Category>(`/admin/categories/${id}`, payload);
}

export function deleteAdminCategory(id: string) {
  return apiClient.delete<void>(`/admin/categories/${id}`);
}

// Orders
export function fetchAdminOrders(params: { status?: OrderStatus; page?: number; page_size?: number } = {}) {
  return apiClient.get<Page<AdminOrderListItem>>(`/admin/orders${toQueryString(params)}`);
}

export function fetchAdminOrder(orderNumber: string) {
  return apiClient.get<AdminOrderDetail>(`/admin/orders/${orderNumber}`);
}

export function updateOrderStatus(orderNumber: string, status: OrderStatus, note?: string) {
  return apiClient.patch<AdminOrderDetail>(`/admin/orders/${orderNumber}/status`, { status, note });
}

// Coupons
export function fetchAdminCoupons() {
  return apiClient.get<AdminCoupon[]>("/admin/coupons");
}

export function createAdminCoupon(payload: AdminCouponInput) {
  return apiClient.post<AdminCoupon>("/admin/coupons", payload);
}

export function updateAdminCoupon(id: string, payload: Partial<AdminCouponInput>) {
  return apiClient.put<AdminCoupon>(`/admin/coupons/${id}`, payload);
}

export function deleteAdminCoupon(id: string) {
  return apiClient.delete<void>(`/admin/coupons/${id}`);
}

// Customers
export function fetchAdminCustomers(params: { q?: string; page?: number; page_size?: number } = {}) {
  return apiClient.get<Page<AdminCustomerListItem>>(`/admin/customers${toQueryString(params)}`);
}

export function fetchAdminCustomer(id: string) {
  return apiClient.get<AdminCustomerDetail>(`/admin/customers/${id}`);
}

// Analytics
export function fetchAnalyticsSummary() {
  return apiClient.get<AnalyticsSummary>("/admin/analytics/summary");
}

// Reviews
export function fetchAdminReviews(params: { is_approved?: boolean; page?: number; page_size?: number } = {}) {
  return apiClient.get<Page<AdminReview>>(`/admin/reviews${toQueryString(params)}`);
}

export function moderateReview(id: string, is_approved: boolean) {
  return apiClient.patch<AdminReview>(`/admin/reviews/${id}`, { is_approved });
}

export function deleteAdminReview(id: string) {
  return apiClient.delete<void>(`/admin/reviews/${id}`);
}
