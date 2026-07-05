export function StarRating({ rating, count, size = "sm" }: { rating: number; count?: number; size?: "sm" | "md" }) {
  const rounded = Math.round(rating);
  const stars = "★★★★★".slice(0, rounded) + "☆☆☆☆☆".slice(0, 5 - rounded);
  return (
    <div className="flex items-center gap-1.5">
      <span className={size === "md" ? "text-sm text-amber-500" : "text-xs text-amber-500"}>{stars}</span>
      {count !== undefined && <span className="text-xs text-text-muted">{rating.toFixed(1)} ({count})</span>}
    </div>
  );
}
