import { useMutation } from "@tanstack/react-query";

import * as api from "../lib/api";
import { useAuthStore } from "../store/authStore";

export function useLogin() {
  const setSession = useAuthStore((s) => s.setSession);
  return useMutation({
    mutationFn: async ({ email, password }: { email: string; password: string }) => {
      const data = await api.login(email, password);
      if (data.user.role !== "admin" && data.user.role !== "staff") {
        throw new Error("This account does not have admin access");
      }
      return data;
    },
    onSuccess: (data) => setSession(data.access_token, data.user),
  });
}

export function useLogout() {
  const clearSession = useAuthStore((s) => s.clearSession);
  return useMutation({
    mutationFn: () => api.logout(),
    onSettled: () => clearSession(),
  });
}
