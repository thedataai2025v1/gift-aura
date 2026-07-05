import { IconGift } from "@tabler/icons-react";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { ReviewSection } from "../components/product/ReviewSection";
import { StarRating } from "../components/common/StarRating";
import { useAddToCart } from "../hooks/useCart";
import { useAddToWishlist, useWishlist } from "../hooks/useWishlist";
import { fetchProduct } from "../lib/api";
import { useAuthStore } from "../store/authStore";

export function ProductDetail() {
  const { slug = "" } = useParams();
  const [quantity, setQuantity] = useState(1);
  const navigate = useNavigate();
  const user = useAuthStore((s) => s.user);
  const addToCart = useAddToCart();
  const addToWishlist = useAddToWishlist();
  const { data: wishlist } = useWishlist();
  const { data: product, isLoading } = useQuery({
    queryKey: ["product", slug],
    queryFn: () => fetchProduct(slug),
  });

  const isWishlisted = !!wishlist?.some((item) => item.product.id === product?.id);

  function handleAddToWishlist() {
    if (!product) return;
    if (!user) {
      navigate("/login");
      return;
    }
    addToWishlist.mutate(product.id);
  }

  function handleAddToCart() {
    if (!product) return;
    if (!user) {
      navigate("/login");
      return;
    }
    addToCart.mutate({ productId: product.id, quantity });
  }

  if (isLoading) return <div className="p-8 text-sm text-text-muted">Loading…</div>;
  if (!product) return <div className="p-8 text-sm text-text-muted">Product not found.</div>;

  return (
    <div>
      <div className="px-8 py-3 text-xs text-text-muted">
        Home › {product.category.name} › <span className="text-brand">{product.name}</span>
      </div>

      <div className="grid grid-cols-1 gap-6 px-8 pb-6 sm:grid-cols-2">
        <div className="flex gap-2">
          <div className="flex flex-col gap-1.5">
            {product.images.map((img) => (
              <div key={img.id} className="h-11 w-11 overflow-hidden rounded-md border border-border">
                <img src={img.url} alt={img.alt_text ?? product.name} className="h-full w-full object-cover" />
              </div>
            ))}
          </div>
          <div className="flex min-h-52 flex-1 items-center justify-center rounded-lg bg-brand-light">
            {product.primary_image ? (
              <img src={product.primary_image.url} alt={product.name} className="max-h-64 max-w-full object-contain" />
            ) : (
              <IconGift className="h-16 w-16 text-brand" />
            )}
          </div>
        </div>

        <div>
          <h1 className="mb-1.5 text-lg font-medium text-text-primary">{product.name}</h1>
          <div className="mb-2">
            <StarRating rating={product.avg_rating} count={product.rating_count} />
          </div>
          <div className="mb-2.5 flex items-baseline gap-2">
            <span className="text-2xl font-medium text-brand">₹{product.base_price.toLocaleString("en-IN")}</span>
            {product.compare_at_price && (
              <>
                <span className="text-sm text-text-muted line-through">
                  ₹{product.compare_at_price.toLocaleString("en-IN")}
                </span>
                <span className="rounded bg-green-50 px-2 py-0.5 text-xs text-green-700">
                  {Math.round((1 - product.base_price / product.compare_at_price) * 100)}% off
                </span>
              </>
            )}
          </div>

          <div className="mb-3 flex flex-wrap gap-1.5">
            {product.tags.map((tag) => (
              <span key={tag.id} className="rounded bg-brand-light px-2 py-0.5 text-[11px] text-brand">
                {tag.name}
              </span>
            ))}
          </div>

          <p className="mb-3 text-sm leading-relaxed text-text-secondary">{product.description}</p>

          <div className="mb-1.5 text-xs font-medium text-text-primary">Quantity</div>
          <div className="mb-3.5 flex items-center gap-2">
            <button
              type="button"
              onClick={() => setQuantity((q) => Math.max(1, q - 1))}
              className="flex h-7 w-7 items-center justify-center rounded border border-border"
            >
              −
            </button>
            <span className="text-sm font-medium">{quantity}</span>
            <button
              type="button"
              onClick={() => setQuantity((q) => Math.min(product.stock_quantity, q + 1))}
              className="flex h-7 w-7 items-center justify-center rounded border border-border"
            >
              +
            </button>
          </div>

          <button
            type="button"
            onClick={handleAddToCart}
            disabled={addToCart.isPending}
            className="mb-2 w-full rounded-md bg-brand py-2.5 text-sm text-white disabled:opacity-60"
          >
            {addToCart.isPending ? "Adding…" : addToCart.isSuccess ? "Added ✓" : "Add to cart"}
          </button>
          <button
            type="button"
            onClick={handleAddToWishlist}
            disabled={isWishlisted || addToWishlist.isPending}
            className="w-full rounded-md border border-brand py-2.5 text-sm text-brand disabled:opacity-60"
          >
            {isWishlisted ? "In wishlist ✓" : "Add to wishlist"}
          </button>

          <div className="mt-2.5 rounded-md bg-surface-1 p-3 text-xs text-text-secondary">
            <div>Free delivery on this order</div>
            <div className="mt-1">Delivered in 3–5 business days</div>
            <div className="mt-1">Easy 7-day returns</div>
          </div>
        </div>
      </div>

      <ReviewSection slug={slug} />
    </div>
  );
}
