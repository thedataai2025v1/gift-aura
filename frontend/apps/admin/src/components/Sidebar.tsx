import { NavLink } from "react-router-dom";

import { useLogout } from "../hooks/useAuth";
import { useAuthStore } from "../store/authStore";

const LINKS = [
  { to: "/", label: "Dashboard" },
  { to: "/products", label: "Products" },
  { to: "/categories", label: "Categories" },
  { to: "/orders", label: "Orders" },
  { to: "/coupons", label: "Coupons" },
  { to: "/customers", label: "Customers" },
  { to: "/reviews", label: "Reviews" },
];

export function Sidebar() {
  const user = useAuthStore((s) => s.user);
  const logout = useLogout();

  return (
    <aside className="flex h-screen w-52 flex-col border-r border-border bg-white">
      <div className="border-b border-border p-4">
        <div className="text-lg font-medium text-brand">GiftAura</div>
        <div className="text-[11px] text-text-muted">Admin</div>
      </div>
      <nav className="flex-1 space-y-0.5 p-2">
        {LINKS.map((link) => (
          <NavLink
            key={link.to}
            to={link.to}
            end={link.to === "/"}
            className={({ isActive }) =>
              `block rounded-md px-3 py-2 text-sm ${
                isActive ? "bg-brand-light font-medium text-brand" : "text-text-secondary hover:bg-surface-1"
              }`
            }
          >
            {link.label}
          </NavLink>
        ))}
      </nav>
      <div className="border-t border-border p-3">
        <div className="mb-2 text-xs text-text-secondary">{user?.full_name}</div>
        <button
          type="button"
          onClick={() => logout.mutate()}
          className="w-full rounded-md border border-border py-1.5 text-xs text-text-secondary hover:text-brand"
        >
          Logout
        </button>
      </div>
    </aside>
  );
}
