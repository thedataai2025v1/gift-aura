import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Link } from "react-router-dom";

import * as api from "../lib/api";

export function Products() {
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["admin-products", search],
    queryFn: () => api.fetchAdminProducts({ q: search || undefined, page_size: 50 }),
  });

  return (
    <div>
      <div className="mb-4 flex items-center justify-between">
        <h1 className="text-lg font-medium text-text-primary">Products</h1>
        <Link to="/products/new" className="rounded-md bg-brand px-3 py-1.5 text-sm text-white">
          + New product
        </Link>
      </div>

      <input
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        placeholder="Search products…"
        className="mb-4 w-full max-w-sm rounded-md border border-border px-3 py-2 text-sm"
      />

      {isLoading ? (
        <div className="text-sm text-text-muted">Loading…</div>
      ) : (
        <div className="overflow-hidden rounded-lg border border-border bg-white">
          <table className="w-full text-sm">
            <thead className="bg-surface-1 text-left text-xs text-text-muted">
              <tr>
                <th className="p-3">Product</th>
                <th className="p-3">SKU</th>
                <th className="p-3">Category</th>
                <th className="p-3">Price</th>
                <th className="p-3">Stock</th>
                <th className="p-3">Status</th>
              </tr>
            </thead>
            <tbody>
              {data?.items.map((product) => (
                <tr key={product.id} className="border-t border-border">
                  <td className="p-3">
                    <Link to={`/products/${product.id}`} className="flex items-center gap-2 hover:text-brand">
                      <div className="flex h-8 w-8 items-center justify-center overflow-hidden rounded bg-brand-light">
                        {product.primary_image ? (
                          <img src={product.primary_image.url} alt="" className="h-full w-full object-cover" />
                        ) : (
                          "🎁"
                        )}
                      </div>
                      {product.name}
                    </Link>
                  </td>
                  <td className="p-3 text-text-muted">{product.sku}</td>
                  <td className="p-3 text-text-muted">{product.category.name}</td>
                  <td className="p-3">₹{product.base_price.toLocaleString("en-IN")}</td>
                  <td className={`p-3 ${product.stock_quantity < 10 ? "text-red-600" : ""}`}>
                    {product.stock_quantity}
                  </td>
                  <td className="p-3">
                    <span className={product.is_active ? "text-green-700" : "text-text-muted"}>
                      {product.is_active ? "Active" : "Inactive"}
                    </span>
                  </td>
                </tr>
              ))}
              {data?.items.length === 0 && (
                <tr>
                  <td colSpan={6} className="p-6 text-center text-text-muted">
                    No products found.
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
