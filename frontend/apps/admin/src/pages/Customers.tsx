import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Link } from "react-router-dom";

import * as api from "../lib/api";

export function Customers() {
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["admin-customers", search],
    queryFn: () => api.fetchAdminCustomers({ q: search || undefined, page_size: 50 }),
  });

  return (
    <div>
      <h1 className="mb-4 text-lg font-medium text-text-primary">Customers</h1>

      <input
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        placeholder="Search by name or email…"
        className="mb-4 w-full max-w-sm rounded-md border border-border px-3 py-2 text-sm"
      />

      {isLoading ? (
        <div className="text-sm text-text-muted">Loading…</div>
      ) : (
        <div className="overflow-hidden rounded-lg border border-border bg-white">
          <table className="w-full text-sm">
            <thead className="bg-surface-1 text-left text-xs text-text-muted">
              <tr>
                <th className="p-3">Name</th>
                <th className="p-3">Email</th>
                <th className="p-3">Phone</th>
                <th className="p-3">Orders</th>
                <th className="p-3">Joined</th>
              </tr>
            </thead>
            <tbody>
              {data?.items.map((customer) => (
                <tr key={customer.id} className="border-t border-border">
                  <td className="p-3">
                    <Link to={`/customers/${customer.id}`} className="text-brand hover:underline">
                      {customer.full_name}
                    </Link>
                  </td>
                  <td className="p-3 text-text-muted">{customer.email}</td>
                  <td className="p-3 text-text-muted">{customer.phone ?? "—"}</td>
                  <td className="p-3">{customer.order_count}</td>
                  <td className="p-3 text-text-muted">
                    {new Date(customer.created_at).toLocaleDateString("en-IN")}
                  </td>
                </tr>
              ))}
              {data?.items.length === 0 && (
                <tr>
                  <td colSpan={5} className="p-6 text-center text-text-muted">
                    No customers found.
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
