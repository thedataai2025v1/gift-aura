import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "react-router-dom";

import { ProductCard } from "../components/product/ProductCard";
import { fetchProducts } from "../lib/api";
import type { ProductSort } from "@giftaura/types";

const SORT_OPTIONS: { value: ProductSort; label: string }[] = [
  { value: "popular", label: "Sort: Popular" },
  { value: "price_asc", label: "Price: Low to high" },
  { value: "price_desc", label: "Price: High to low" },
  { value: "newest", label: "Newest" },
];

export function CategoryListing() {
  const { slug = "" } = useParams();
  const [sort, setSort] = useState<ProductSort>("popular");
  const [maxPrice, setMaxPrice] = useState(5000);

  const { data, isLoading } = useQuery({
    queryKey: ["products", { category: slug, sort, maxPrice }],
    queryFn: () => fetchProducts({ category: slug, sort, max_price: maxPrice, page_size: 24 }),
  });

  const categoryTitle = slug
    .split("-")
    .map((w) => w[0]?.toUpperCase() + w.slice(1))
    .join(" ");

  return (
    <div>
      <div className="border-b border-border px-8 py-3 text-base font-medium">
        {categoryTitle}{" "}
        {data && <span className="text-sm font-normal text-text-muted">({data.total} products)</span>}
      </div>

      <div className="grid grid-cols-1 gap-0 sm:grid-cols-[200px_1fr]">
        <aside className="border-r border-border p-4">
          <div className="mb-2 text-xs font-medium text-text-primary">Filter by price</div>
          <input
            type="range"
            min={0}
            max={5000}
            value={maxPrice}
            onChange={(e) => setMaxPrice(Number(e.target.value))}
            className="w-full"
          />
          <div className="text-xs text-text-muted">₹0 — ₹{maxPrice.toLocaleString("en-IN")}</div>
        </aside>

        <div className="p-4">
          <div className="mb-3 flex items-center justify-between text-xs text-text-secondary">
            <span>{data?.total ?? 0} products</span>
            <select
              value={sort}
              onChange={(e) => setSort(e.target.value as ProductSort)}
              className="rounded-md border border-border px-2 py-1 text-xs"
            >
              {SORT_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>

          {isLoading ? (
            <div className="text-sm text-text-muted">Loading…</div>
          ) : (
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
              {data?.items.map((product) => (
                <ProductCard key={product.id} product={product} showAddToCart />
              ))}
              {data?.items.length === 0 && (
                <div className="col-span-full text-sm text-text-muted">No products found.</div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
