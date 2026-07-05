import type { OrderStatus } from "@giftaura/types";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "react-router-dom";

import * as api from "../lib/api";

// Mirrors backend `order_service.ALLOWED_STATUS_TRANSITIONS` — UI convenience only;
// the backend re-validates independently regardless of what's shown here.
const ALLOWED_TRANSITIONS: Record<OrderStatus, OrderStatus[]> = {
  pending: ["confirmed", "cancelled"],
  confirmed: ["processing", "cancelled"],
  processing: ["shipped", "cancelled"],
  shipped: ["delivered", "cancelled"],
  delivered: ["refunded"],
  cancelled: [],
  refunded: [],
};

export function OrderDetail() {
  const { orderNumber = "" } = useParams();
  const queryClient = useQueryClient();
  const [note, setNote] = useState("");
  const { data: order, isLoading } = useQuery({
    queryKey: ["admin-order", orderNumber],
    queryFn: () => api.fetchAdminOrder(orderNumber),
  });

  const updateStatusMutation = useMutation({
    mutationFn: (status: OrderStatus) => api.updateOrderStatus(orderNumber, status, note || undefined),
    onSuccess: () => {
      setNote("");
      queryClient.invalidateQueries({ queryKey: ["admin-order", orderNumber] });
      queryClient.invalidateQueries({ queryKey: ["admin-orders"] });
    },
  });

  if (isLoading) return <div className="text-sm text-text-muted">Loading…</div>;
  if (!order) return <div className="text-sm text-text-muted">Order not found.</div>;

  const nextStatuses = ALLOWED_TRANSITIONS[order.status] ?? [];

  return (
    <div className="max-w-3xl">
      <h1 className="mb-1 text-lg font-medium text-text-primary">{order.order_number}</h1>
      <p className="mb-4 text-sm text-text-muted">
        {order.customer_name} · {order.customer_email}
      </p>

      <div className="mb-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div className="rounded-lg border border-border bg-white p-4">
          <div className="mb-2 text-sm font-medium">Items</div>
          {order.items.map((item) => (
            <div key={item.id} className="flex justify-between py-1 text-sm">
              <span>
                {item.product_name_snapshot} × {item.quantity}
              </span>
              <span>₹{item.line_total.toLocaleString("en-IN")}</span>
            </div>
          ))}
          <div className="mt-2 space-y-0.5 border-t border-border pt-2 text-sm text-text-secondary">
            <div className="flex justify-between">
              <span>Subtotal</span>
              <span>₹{order.subtotal.toLocaleString("en-IN")}</span>
            </div>
            <div className="flex justify-between">
              <span>Shipping</span>
              <span>₹{order.shipping_fee.toLocaleString("en-IN")}</span>
            </div>
            {order.discount_amount > 0 && (
              <div className="flex justify-between text-green-700">
                <span>Discount</span>
                <span>−₹{order.discount_amount.toLocaleString("en-IN")}</span>
              </div>
            )}
            <div className="flex justify-between font-medium text-text-primary">
              <span>Total</span>
              <span>₹{order.total_amount.toLocaleString("en-IN")}</span>
            </div>
          </div>
        </div>

        <div className="rounded-lg border border-border bg-white p-4">
          <div className="mb-2 text-sm font-medium">Shipping address</div>
          <p className="text-sm text-text-secondary">
            {order.ship_first_name} {order.ship_last_name}
            <br />
            {order.ship_line1}
            {order.ship_line2 && <>, {order.ship_line2}</>}
            <br />
            {order.ship_city}, {order.ship_state} {order.ship_pincode}
            <br />
            {order.ship_phone}
          </p>
          <div className="mt-3 text-xs text-text-muted">
            Payment: {order.payment_method.toUpperCase()} · {order.payment_status}
          </div>
        </div>
      </div>

      <div className="mb-4 rounded-lg border border-border bg-white p-4">
        <div className="mb-2 text-sm font-medium">Status: <span className="capitalize text-brand">{order.status}</span></div>

        {nextStatuses.length > 0 && (
          <div className="flex flex-wrap items-center gap-2">
            <input
              value={note}
              onChange={(e) => setNote(e.target.value)}
              placeholder="Optional note"
              className="flex-1 rounded-md border border-border px-2 py-1.5 text-xs"
            />
            {nextStatuses.map((next) => (
              <button
                key={next}
                type="button"
                onClick={() => updateStatusMutation.mutate(next)}
                disabled={updateStatusMutation.isPending}
                className="rounded-md border border-brand px-3 py-1.5 text-xs capitalize text-brand disabled:opacity-60"
              >
                Mark {next}
              </button>
            ))}
          </div>
        )}

        <div className="mt-3 space-y-1 border-t border-border pt-3">
          {order.status_history.map((entry, i) => (
            <div key={i} className="text-xs text-text-secondary">
              <span className="capitalize text-text-primary">{entry.status}</span> —{" "}
              {new Date(entry.changed_at).toLocaleString("en-IN")}
              {entry.note && <span className="text-text-muted"> ({entry.note})</span>}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
