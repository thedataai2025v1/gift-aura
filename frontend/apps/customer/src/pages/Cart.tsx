import { Link, useNavigate } from "react-router-dom";

import { useCart, useRemoveCartItem, useUpdateCartItem } from "../hooks/useCart";
import { useAuthStore } from "../store/authStore";

export function Cart() {
  const user = useAuthStore((s) => s.user);
  const navigate = useNavigate();
  const { data: cart, isLoading } = useCart();
  const updateItem = useUpdateCartItem();
  const removeItem = useRemoveCartItem();

  if (!user) {
    return (
      <div className="px-8 py-12 text-center">
        <p className="mb-3 text-sm text-text-secondary">Please login to view your cart.</p>
        <Link to="/login" className="rounded-md bg-brand px-4 py-2 text-sm text-white">
          Login
        </Link>
      </div>
    );
  }

  if (isLoading) return <div className="p-8 text-sm text-text-muted">Loading…</div>;

  if (!cart || cart.items.length === 0) {
    return (
      <div className="px-8 py-12 text-center">
        <p className="mb-3 text-sm text-text-secondary">Your cart is empty.</p>
        <Link to="/" className="rounded-md bg-brand px-4 py-2 text-sm text-white">
          Continue shopping
        </Link>
      </div>
    );
  }

  return (
    <div className="px-8 py-6">
      <h1 className="mb-4 text-lg font-medium text-text-primary">Your cart ({cart.items.length})</h1>

      <div className="space-y-3">
        {cart.items.map((item) => (
          <div key={item.id} className="flex items-center gap-3 rounded-lg border border-border p-3">
            <div className="flex h-14 w-14 items-center justify-center overflow-hidden rounded-md bg-brand-light">
              {item.product.primary_image ? (
                <img src={item.product.primary_image.url} alt={item.product.name} className="h-full w-full object-cover" />
              ) : (
                <span className="text-xl">🎁</span>
              )}
            </div>
            <div className="flex-1">
              <div className="text-sm font-medium text-text-primary">{item.product.name}</div>
              <div className="text-xs text-text-muted">₹{item.unit_price_snapshot.toLocaleString("en-IN")} each</div>
            </div>
            <div className="flex items-center gap-1.5">
              <button
                type="button"
                onClick={() => updateItem.mutate({ itemId: item.id, quantity: Math.max(1, item.quantity - 1) })}
                className="flex h-7 w-7 items-center justify-center rounded border border-border"
              >
                −
              </button>
              <span className="w-6 text-center text-sm">{item.quantity}</span>
              <button
                type="button"
                onClick={() => updateItem.mutate({ itemId: item.id, quantity: item.quantity + 1 })}
                className="flex h-7 w-7 items-center justify-center rounded border border-border"
              >
                +
              </button>
            </div>
            <div className="w-20 text-right text-sm font-medium text-brand">
              ₹{item.line_total.toLocaleString("en-IN")}
            </div>
            <button
              type="button"
              onClick={() => removeItem.mutate(item.id)}
              className="text-xs text-text-muted hover:text-brand"
            >
              Remove
            </button>
          </div>
        ))}
      </div>

      <div className="mt-6 flex items-center justify-between border-t border-border pt-4">
        <div className="text-sm text-text-secondary">Subtotal</div>
        <div className="text-lg font-medium text-brand">₹{cart.subtotal.toLocaleString("en-IN")}</div>
      </div>

      <button
        type="button"
        onClick={() => navigate("/checkout")}
        className="mt-4 w-full rounded-md bg-brand py-2.5 text-sm text-white sm:w-auto sm:px-8"
      >
        Proceed to checkout
      </button>
    </div>
  );
}
