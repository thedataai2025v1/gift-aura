import { Link } from "react-router-dom";

import { ProductCard } from "../components/product/ProductCard";
import { useRemoveFromWishlist, useWishlist } from "../hooks/useWishlist";
import { useAuthStore } from "../store/authStore";

export function Wishlist() {
  const user = useAuthStore((s) => s.user);
  const { data: items, isLoading } = useWishlist();
  const removeMutation = useRemoveFromWishlist();

  if (!user) {
    return (
      <div className="px-8 py-12 text-center">
        <p className="mb-3 text-sm text-text-secondary">Please login to view your wishlist.</p>
        <Link to="/login" className="rounded-md bg-brand px-4 py-2 text-sm text-white">
          Login
        </Link>
      </div>
    );
  }

  if (isLoading) return <div className="p-8 text-sm text-text-muted">Loading…</div>;

  if (!items || items.length === 0) {
    return (
      <div className="px-8 py-12 text-center">
        <p className="mb-3 text-sm text-text-secondary">Your wishlist is empty.</p>
        <Link to="/" className="rounded-md bg-brand px-4 py-2 text-sm text-white">
          Discover gifts
        </Link>
      </div>
    );
  }

  return (
    <div className="px-8 py-6">
      <h1 className="mb-4 text-lg font-medium text-text-primary">My wishlist</h1>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        {items.map((item) => (
          <div key={item.id} className="relative">
            <ProductCard product={item.product} />
            <button
              type="button"
              onClick={() => removeMutation.mutate(item.product.id)}
              className="absolute right-2 top-2 rounded-full bg-white/90 px-2 py-1 text-xs text-brand shadow"
            >
              Remove
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
