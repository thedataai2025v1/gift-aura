import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";

import * as api from "../lib/api";

export function CustomerDetail() {
  const { id = "" } = useParams();
  const { data: customer, isLoading } = useQuery({
    queryKey: ["admin-customer", id],
    queryFn: () => api.fetchAdminCustomer(id),
  });

  if (isLoading) return <div className="text-sm text-text-muted">Loading…</div>;
  if (!customer) return <div className="text-sm text-text-muted">Customer not found.</div>;

  return (
    <div className="max-w-2xl">
      <h1 className="mb-1 text-lg font-medium text-text-primary">{customer.full_name}</h1>
      <p className="mb-4 text-sm text-text-muted">
        {customer.email} {customer.phone && `· ${customer.phone}`}
      </p>

      <div className="mb-4 rounded-lg border border-border bg-white p-4">
        <div className="mb-2 text-sm font-medium">Addresses</div>
        {customer.addresses.length === 0 ? (
          <p className="text-xs text-text-muted">No saved addresses.</p>
        ) : (
          <div className="space-y-2">
            {customer.addresses.map((address) => (
              <div key={address.id} className="text-sm text-text-secondary">
                {address.first_name} {address.last_name} — {address.line1}, {address.city}, {address.state}{" "}
                {address.pincode}
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="rounded-lg border border-border bg-white p-4">
        <div className="mb-2 text-sm font-medium">Orders ({customer.order_count})</div>
        {customer.orders.map((order) => (
          <Link
            key={order.id}
            to={`/orders/${order.order_number}`}
            className="flex justify-between border-t border-border py-2 text-sm first:border-t-0 hover:text-brand"
          >
            <span>{order.order_number}</span>
            <span className="capitalize text-text-muted">{order.status}</span>
            <span>₹{order.total_amount.toLocaleString("en-IN")}</span>
          </Link>
        ))}
      </div>
    </div>
  );
}
