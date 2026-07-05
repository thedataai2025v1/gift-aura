import { useMutation } from "@tanstack/react-query";

import * as api from "../lib/api";
import { useAuthStore } from "../store/authStore";

export function useLogin() {
  const setSession = useAuthStore((s) => s.setSession);
  return useMutation({
    mutationFn: ({ email, password }: { email: string; password: string }) => api.login(email, password),
    onSuccess: (data) => setSession(data.access_token, data.user),
  });
}

export function useRegister() {
  const setSession = useAuthStore((s) => s.setSession);
  return useMutation({
    mutationFn: (payload: { email: string; password: string; full_name: string; phone?: string }) =>
      api.register(payload.email, payload.password, payload.full_name, payload.phone),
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
