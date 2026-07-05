import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { fetchAnalyticsSummary } from "../lib/api";

export function Dashboard() {
  const { data, isLoading } = useQuery({ queryKey: ["analytics-summary"], queryFn: fetchAnalyticsSummary });

  if (isLoading) return <div className="text-sm text-text-muted">Loading…</div>;
  if (!data) return null;

  const maxRevenue = Math.max(...data.last_7_days.map((d) => d.revenue), 1);

  return (
    <div>
      <h1 className="mb-4 text-lg font-medium text-text-primary">Dashboard</h1>

      <div className="mb-6 grid grid-cols-2 gap-3 sm:grid-cols-4">
        <StatCard label="Today's orders" value={data.today_orders_count} />
        <StatCard label="Today's revenue" value={`₹${data.today_revenue.toLocaleString("en-IN")}`} />
        <StatCard label="Total customers" value={data.total_customers} />
        <StatCard label="Total products" value={data.total_products} />
      </div>

      <div className="mb-6 rounded-lg border border-border bg-white p-4">
        <div className="mb-3 text-sm font-medium text-text-primary">Last 7 days</div>
        <div className="flex items-end gap-2" style={{ height: 120 }}>
          {data.last_7_days.map((day) => (
            <div key={day.date} className="flex flex-1 flex-col items-center gap-1">
              <div
                className="w-full rounded-t bg-brand"
                style={{ height: `${Math.max(4, (day.revenue / maxRevenue) * 100)}px` }}
                title={`₹${day.revenue.toLocaleString("en-IN")} — ${day.orders} orders`}
              />
              <div className="text-[10px] text-text-muted">{day.date.slice(5)}</div>
            </div>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div className="rounded-lg border border-border bg-white p-4">
          <div className="mb-2 text-sm font-medium text-text-primary">Low stock products</div>
          {data.low_stock_products.length === 0 ? (
            <p className="text-xs text-text-muted">Nothing low on stock.</p>
          ) : (
            <ul className="space-y-1.5">
              {data.low_stock_products.map((p) => (
                <li key={p.id} className="flex justify-between text-sm">
                  <Link to={`/products/${p.id}`} className="text-text-primary hover:text-brand">
                    {p.name}
                  </Link>
                  <span className="text-red-600">{p.stock_quantity} left</span>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="rounded-lg border border-border bg-white p-4">
          <div className="mb-2 text-sm font-medium text-text-primary">Recent orders</div>
          <ul className="space-y-1.5">
            {data.recent_orders.map((order) => (
              <li key={order.id} className="flex justify-between text-sm">
                <Link to={`/orders/${order.order_number}`} className="text-text-primary hover:text-brand">
                  {order.order_number}
                </Link>
                <span className="text-text-muted">₹{order.total_amount.toLocaleString("en-IN")}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="rounded-lg border border-border bg-white p-4">
      <div className="text-xs text-text-muted">{label}</div>
      <div className="mt-1 text-xl font-medium text-brand">{value}</div>
    </div>
  );
}
