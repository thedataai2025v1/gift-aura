import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";

import { fetchOrder } from "../lib/api";

export function OrderConfirmation() {
  const { orderNumber = "" } = useParams();
  const { data: order, isLoading } = useQuery({
    queryKey: ["order", orderNumber],
    queryFn: () => fetchOrder(orderNumber),
  });

  if (isLoading) return <div className="p-8 text-sm text-text-muted">Loading…</div>;
  if (!order) return <div className="p-8 text-sm text-text-muted">Order not found.</div>;

  return (
    <div className="mx-auto max-w-lg px-8 py-12 text-center">
      <div className="mb-3 text-4xl">🎉</div>
      <h1 className="mb-1 text-xl font-medium text-brand">Order placed!</h1>
      <p className="mb-4 text-sm text-text-secondary">
        Your order <strong>{order.order_number}</strong> has been {order.payment_method === "cod" ? "confirmed" : "confirmed and paid"}.
      </p>

      <div className="mb-4 rounded-lg border border-border p-4 text-left text-sm">
        {order.items.map((item) => (
          <div key={item.id} className="flex justify-between py-1">
            <span>
              {item.product_name_snapshot} × {item.quantity}
            </span>
            <span>₹{item.line_total.toLocaleString("en-IN")}</span>
          </div>
        ))}
        <div className="mt-2 flex justify-between border-t border-border pt-2 font-medium">
          <span>Total paid</span>
          <span>₹{order.total_amount.toLocaleString("en-IN")}</span>
        </div>
      </div>

      <p className="mb-4 text-xs text-text-muted">
        Delivering to {order.ship_line1}, {order.ship_city}, {order.ship_state} {order.ship_pincode}
      </p>

      <div className="flex justify-center gap-3">
        <Link to="/account/orders" className="rounded-md border border-brand px-4 py-2 text-sm text-brand">
          View my orders
        </Link>
        <Link to="/" className="rounded-md bg-brand px-4 py-2 text-sm text-white">
          Continue shopping
        </Link>
      </div>
    </div>
  );
}
