import { createApiClient } from "@giftaura/api-client";

import { useAuthStore } from "../store/authStore";

export const apiClient = createApiClient({
  baseUrl: "/api/v1",
  getAccessToken: () => useAuthStore.getState().accessToken,
  onUnauthorized: async () => {
    try {
      const response = await fetch("/api/v1/auth/refresh", { method: "POST", credentials: "include" });
      if (!response.ok) throw new Error("refresh failed");
      const body = await response.json();
      useAuthStore.getState().setSession(body.access_token, body.user);
    } catch {
      useAuthStore.getState().clearSession();
    }
  },
});
