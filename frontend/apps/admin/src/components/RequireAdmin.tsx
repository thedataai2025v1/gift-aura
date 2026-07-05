import { Navigate, Outlet } from "react-router-dom";

import { useAuthStore } from "../store/authStore";

export function RequireAdmin() {
  const user = useAuthStore((s) => s.user);

  if (!user || (user.role !== "admin" && user.role !== "staff")) {
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
}
