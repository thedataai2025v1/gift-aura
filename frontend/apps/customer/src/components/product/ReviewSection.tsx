import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import * as api from "../../lib/api";
import { useAuthStore } from "../../store/authStore";
import { StarRating } from "../common/StarRating";

export function ReviewSection({ slug }: { slug: string }) {
  const user = useAuthStore((s) => s.user);
  const queryClient = useQueryClient();
  const { data, isLoading } = useQuery({
    queryKey: ["reviews", slug],
    queryFn: () => api.fetchProductReviews(slug),
  });

  const invalidate = () => {
    queryClient.invalidateQueries({ queryKey: ["reviews", slug] });
    queryClient.invalidateQueries({ queryKey: ["product", slug] });
  };

  const reviews = data?.items ?? [];
  const myReview = user ? reviews.find((r) => r.user_id === user.id) : undefined;

  return (
    <div className="border-t border-border px-8 py-6">
      <h2 className="mb-3 text-base font-medium text-text-primary">Customer reviews</h2>

      {user && <ReviewForm slug={slug} existing={myReview} onSaved={invalidate} />}

      {isLoading ? (
        <p className="text-sm text-text-muted">Loading reviews…</p>
      ) : reviews.length === 0 ? (
        <p className="text-sm text-text-muted">No reviews yet. Be the first to share your thoughts!</p>
      ) : (
        <div className="mt-4 space-y-3">
          {reviews.map((review) => (
            <div key={review.id} className="rounded-lg border border-border p-3">
              <div className="flex items-center justify-between">
                <div className="text-sm font-medium text-text-primary">{review.reviewer_name}</div>
                <div className="text-xs text-text-muted">
                  {new Date(review.created_at).toLocaleDateString("en-IN", { month: "long", year: "numeric" })}
                </div>
              </div>
              <div className="my-1">
                <StarRating rating={review.rating} />
              </div>
              {review.is_verified_purchase && (
                <span className="mb-1 inline-block rounded bg-green-50 px-1.5 py-0.5 text-[10px] text-green-700">
                  Verified purchase
                </span>
              )}
              {review.title && <div className="text-sm font-medium">{review.title}</div>}
              <p className="mt-0.5 text-sm text-text-secondary">{review.body}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function ReviewForm({
  slug,
  existing,
  onSaved,
}: {
  slug: string;
  existing?: { id: string; rating: number; title: string | null; body: string };
  onSaved: () => void;
}) {
  const [rating, setRating] = useState(existing?.rating ?? 5);
  const [title, setTitle] = useState(existing?.title ?? "");
  const [body, setBody] = useState(existing?.body ?? "");
  const [editing, setEditing] = useState(!existing);

  const saveMutation = useMutation({
    mutationFn: () =>
      existing
        ? api.updateReview(slug, existing.id, { rating, title: title || undefined, body })
        : api.createReview(slug, { rating, title: title || undefined, body }),
    onSuccess: () => {
      onSaved();
      setEditing(false);
    },
  });

  const deleteMutation = useMutation({
    mutationFn: () => api.deleteReview(slug, existing!.id),
    onSuccess: onSaved,
  });

  if (existing && !editing) {
    return (
      <div className="mb-4 rounded-lg bg-surface-1 p-3 text-sm">
        <div className="mb-1 font-medium text-text-primary">Your review</div>
        <StarRating rating={existing.rating} />
        <p className="mt-1 text-text-secondary">{existing.body}</p>
        <div className="mt-2 flex gap-3 text-xs">
          <button type="button" onClick={() => setEditing(true)} className="text-brand">
            Edit
          </button>
          <button type="button" onClick={() => deleteMutation.mutate()} className="text-text-muted hover:text-red-600">
            Delete
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="mb-4 rounded-lg border border-border p-3">
      <div className="mb-2 text-sm font-medium text-text-primary">
        {existing ? "Edit your review" : "Write a review"}
      </div>
      <div className="mb-2 flex gap-1">
        {[1, 2, 3, 4, 5].map((star) => (
          <button
            key={star}
            type="button"
            onClick={() => setRating(star)}
            className={`text-lg ${star <= rating ? "text-amber-500" : "text-border"}`}
          >
            ★
          </button>
        ))}
      </div>
      <input
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        placeholder="Title (optional)"
        className="mb-2 w-full rounded-md border border-border px-3 py-2 text-sm"
      />
      <textarea
        value={body}
        onChange={(e) => setBody(e.target.value)}
        placeholder="Share your experience with this product…"
        rows={2}
        className="mb-2 w-full rounded-md border border-border px-3 py-2 text-sm"
      />
      <div className="flex gap-2">
        <button
          type="button"
          onClick={() => saveMutation.mutate()}
          disabled={saveMutation.isPending || !body.trim()}
          className="rounded-md bg-brand px-4 py-1.5 text-xs text-white disabled:opacity-60"
        >
          {saveMutation.isPending ? "Saving…" : "Submit review"}
        </button>
        {existing && (
          <button
            type="button"
            onClick={() => setEditing(false)}
            className="rounded-md border border-border px-4 py-1.5 text-xs text-text-secondary"
          >
            Cancel
          </button>
        )}
      </div>
      {saveMutation.isError && <p className="mt-1 text-xs text-red-600">Could not save your review.</p>}
    </div>
  );
}
