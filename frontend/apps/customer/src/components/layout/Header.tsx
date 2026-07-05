import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { useCart } from "../../hooks/useCart";
import { fetchCategories } from "../../lib/api";
import { useAuthStore } from "../../store/authStore";

export function Header() {
  const user = useAuthStore((s) => s.user);
  const { data: categories } = useQuery({ queryKey: ["categories"], queryFn: fetchCategories });
  const { data: cart } = useCart();
  const itemCount = cart?.items.reduce((sum, item) => sum + item.quantity, 0) ?? 0;

  return (
    <header className="border-b border-border">
      <div className="flex items-center justify-between bg-brand px-5 py-2 text-xs text-white">
        <span>Free shipping on orders above ₹999</span>
        <span>+91 98765 43210</span>
      </div>

      <div className="flex items-center justify-between border-b border-border px-5 py-3">
        <Link to="/" className="block">
          <div className="text-lg font-medium text-brand">GiftAura</div>
          <div className="text-[11px] text-text-muted">Gifts for Every Moment</div>
        </Link>

        <div className="mx-5 max-w-md flex-1">
          <input
            type="text"
            placeholder="Search for gifts..."
            className="w-full rounded-md border border-border px-3 py-2 text-sm"
          />
        </div>

        <div className="flex items-center gap-4 text-sm text-text-secondary">
          {user ? (
            <Link to="/account" className="hover:text-brand">
              {user.full_name.split(" ")[0]}
            </Link>
          ) : (
            <Link to="/login" className="hover:text-brand">
              Login
            </Link>
          )}
          <Link to="/wishlist" className="hover:text-brand">
            Wishlist
          </Link>
          <Link to="/cart" className="font-medium text-brand">
            Cart ({itemCount})
          </Link>
        </div>
      </div>

      <nav className="flex flex-wrap gap-5 px-5 py-2 text-sm text-text-secondary">
        <Link to="/" className="font-medium text-brand">
          Home
        </Link>
        {categories?.map((category) => (
          <Link key={category.id} to={`/category/${category.slug}`} className="hover:text-brand">
            {category.name}
          </Link>
        ))}
      </nav>
    </header>
  );
}
