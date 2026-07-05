import { useEffect, useState } from "react";

import { useAuthStore } from "../store/authStore";

export function useBootstrapAuth() {
  const [isReady, setIsReady] = useState(false);
  const setSession = useAuthStore((s) => s.setSession);

  useEffect(() => {
    let cancelled = false;

    async function bootstrap() {
      try {
        const response = await fetch("/api/v1/auth/refresh", { method: "POST", credentials: "include" });
        if (response.ok) {
          const body = await response.json();
          if (!cancelled) setSession(body.access_token, body.user);
        }
      } finally {
        if (!cancelled) setIsReady(true);
      }
    }

    bootstrap();
    return () => {
      cancelled = true;
    };
  }, [setSession]);

  return isReady;
}
