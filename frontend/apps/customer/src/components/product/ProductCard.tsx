import type { ProductListItem } from "@giftaura/types";
import { IconGift } from "@tabler/icons-react";
import { Link } from "react-router-dom";

import { useAddToCart } from "../../hooks/useCart";

export function ProductCard({
  product,
  showAddToCart = false,
}: {
  product: ProductListItem;
  showAddToCart?: boolean;
}) {
  const addToCart = useAddToCart();

  return (
    <div className="overflow-hidden rounded-lg border border-border transition hover:shadow-sm">
      <Link to={`/product/${product.slug}`} className="block">
        <div className="flex h-28 items-center justify-center bg-brand-light">
          {product.primary_image ? (
            <img
              src={product.primary_image.url}
              alt={product.primary_image.alt_text ?? product.name}
              className="h-full w-full object-cover"
            />
          ) : (
            <IconGift className="h-8 w-8 text-brand" />
          )}
        </div>
        <div className="p-2.5">
          <div className="text-sm font-medium text-text-primary">{product.name}</div>
          <div className="mt-1 flex items-center gap-2">
            <span className="text-sm text-brand">₹{product.base_price.toLocaleString("en-IN")}</span>
            {product.compare_at_price && (
              <span className="text-xs text-text-muted line-through">
                ₹{product.compare_at_price.toLocaleString("en-IN")}
              </span>
            )}
          </div>
        </div>
      </Link>
      {showAddToCart && (
        <button
          type="button"
          onClick={() => addToCart.mutate({ productId: product.id })}
          disabled={addToCart.isPending}
          className="mx-2.5 mb-2.5 w-[calc(100%-1.25rem)] rounded-md bg-brand py-1.5 text-xs text-white disabled:opacity-60"
        >
          {addToCart.isPending ? "Adding…" : "Add to cart"}
        </button>
      )}
    </div>
  );
}
