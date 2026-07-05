import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { fetchMyOrders } from "../lib/api";

const STATUS_LABEL: Record<string, string> = {
  pending: "Pending",
  confirmed: "Confirmed",
  processing: "Processing",
  shipped: "Shipped",
  delivered: "Delivered",
  cancelled: "Cancelled",
  refunded: "Refunded",
};

export function OrderHistory() {
  const { data: orders, isLoading } = useQuery({ queryKey: ["orders"], queryFn: fetchMyOrders });

  if (isLoading) return <div className="p-8 text-sm text-text-muted">Loading…</div>;

  if (!orders || orders.length === 0) {
    return (
      <div className="px-8 py-12 text-center">
        <p className="mb-3 text-sm text-text-secondary">You haven't placed any orders yet.</p>
        <Link to="/" className="rounded-md bg-brand px-4 py-2 text-sm text-white">
          Start shopping
        </Link>
      </div>
    );
  }

  return (
    <div className="px-8 py-6">
      <h1 className="mb-4 text-lg font-medium text-text-primary">My orders</h1>
      <div className="space-y-2.5">
        {orders.map((order) => (
          <Link
            key={order.id}
            to={`/order-confirmation/${order.order_number}`}
            className="flex items-center justify-between rounded-lg border border-border p-3 text-sm hover:shadow-sm"
          >
            <div>
              <div className="font-medium text-text-primary">{order.order_number}</div>
              <div className="text-xs text-text-muted">{new Date(order.placed_at).toLocaleDateString("en-IN")}</div>
            </div>
            <div className="rounded bg-brand-light px-2 py-0.5 text-xs text-brand">
              {STATUS_LABEL[order.status] ?? order.status}
            </div>
            <div className="font-medium text-brand">₹{order.total_amount.toLocaleString("en-IN")}</div>
          </Link>
        ))}
      </div>
    </div>
  );
}
