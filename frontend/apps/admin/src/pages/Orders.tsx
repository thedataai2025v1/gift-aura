import type { OrderStatus } from "@giftaura/types";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Link } from "react-router-dom";

import * as api from "../lib/api";

const STATUSES: (OrderStatus | "")[] = [
  "",
  "pending",
  "confirmed",
  "processing",
  "shipped",
  "delivered",
  "cancelled",
  "refunded",
];

export function Orders() {
  const [status, setStatus] = useState<OrderStatus | "">("");
  const { data, isLoading } = useQuery({
    queryKey: ["admin-orders", status],
    queryFn: () => api.fetchAdminOrders({ status: status || undefined, page_size: 50 }),
  });

  return (
    <div>
      <h1 className="mb-4 text-lg font-medium text-text-primary">Orders</h1>

      <select
        value={status}
        onChange={(e) => setStatus(e.target.value as OrderStatus | "")}
        className="mb-4 rounded-md border border-border px-3 py-2 text-sm"
      >
        {STATUSES.map((s) => (
          <option key={s} value={s}>
            {s === "" ? "All statuses" : s}
          </option>
        ))}
      </select>

      {isLoading ? (
        <div className="text-sm text-text-muted">Loading…</div>
      ) : (
        <div className="overflow-hidden rounded-lg border border-border bg-white">
          <table className="w-full text-sm">
            <thead className="bg-surface-1 text-left text-xs text-text-muted">
              <tr>
                <th className="p-3">Order</th>
                <th className="p-3">Customer</th>
                <th className="p-3">Placed</th>
                <th className="p-3">Status</th>
                <th className="p-3">Payment</th>
                <th className="p-3">Total</th>
              </tr>
            </thead>
            <tbody>
              {data?.items.map((order) => (
                <tr key={order.id} className="border-t border-border">
                  <td className="p-3">
                    <Link to={`/orders/${order.order_number}`} className="text-brand hover:underline">
                      {order.order_number}
                    </Link>
                  </td>
                  <td className="p-3">
                    <div>{order.customer_name}</div>
                    <div className="text-xs text-text-muted">{order.customer_email}</div>
                  </td>
                  <td className="p-3 text-text-muted">{new Date(order.placed_at).toLocaleDateString("en-IN")}</td>
                  <td className="p-3 capitalize">{order.status}</td>
                  <td className="p-3 text-text-muted">
                    {order.payment_method.toUpperCase()} · {order.payment_status}
                  </td>
                  <td className="p-3">₹{order.total_amount.toLocaleString("en-IN")}</td>
                </tr>
              ))}
              {data?.items.length === 0 && (
                <tr>
                  <td colSpan={6} className="p-6 text-center text-text-muted">
                    No orders found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
