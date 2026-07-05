import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import * as api from "../lib/api";

export function Reviews() {
  const [filter, setFilter] = useState<"all" | "approved" | "pending">("all");
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["admin-reviews", filter],
    queryFn: () =>
      api.fetchAdminReviews({
        is_approved: filter === "all" ? undefined : filter === "approved",
        page_size: 50,
      }),
  });

  const invalidate = () => queryClient.invalidateQueries({ queryKey: ["admin-reviews"] });

  const moderateMutation = useMutation({
    mutationFn: ({ id, isApproved }: { id: string; isApproved: boolean }) => api.moderateReview(id, isApproved),
    onSuccess: invalidate,
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteAdminReview(id),
    onSuccess: invalidate,
  });

  return (
    <div>
      <div className="mb-4 flex items-center justify-between">
        <h1 className="text-lg font-medium text-text-primary">Reviews</h1>
        <select
          value={filter}
          onChange={(e) => setFilter(e.target.value as "all" | "approved" | "pending")}
          className="rounded-md border border-border px-3 py-1.5 text-sm"
        >
          <option value="all">All reviews</option>
          <option value="approved">Approved only</option>
          <option value="pending">Pending/rejected only</option>
        </select>
      </div>

      {isLoading ? (
        <div className="text-sm text-text-muted">Loading…</div>
      ) : (
        <div className="space-y-2.5">
          {data?.items.map((review) => (
            <div key={review.id} className="rounded-lg border border-border bg-white p-4">
              <div className="mb-1 flex items-center justify-between">
                <div className="text-sm font-medium text-text-primary">
                  {review.product_name} <span className="text-text-muted">— {review.reviewer_name}</span>
                </div>
                <span className={review.is_approved ? "text-xs text-green-700" : "text-xs text-red-600"}>
                  {review.is_approved ? "Approved" : "Rejected"}
                </span>
              </div>
              <div className="mb-1 text-amber-500">{"★".repeat(review.rating)}{"☆".repeat(5 - review.rating)}</div>
              {review.title && <div className="text-sm font-medium">{review.title}</div>}
              <p className="mt-0.5 text-sm text-text-secondary">{review.body}</p>
              <div className="mt-2 flex gap-3 text-xs">
                {!review.is_approved && (
                  <button
                    type="button"
                    onClick={() => moderateMutation.mutate({ id: review.id, isApproved: true })}
                    className="text-green-700"
                  >
                    Approve
                  </button>
                )}
                {review.is_approved && (
                  <button
                    type="button"
                    onClick={() => moderateMutation.mutate({ id: review.id, isApproved: false })}
                    className="text-red-600"
                  >
                    Reject
                  </button>
                )}
                <button
                  type="button"
                  onClick={() => deleteMutation.mutate(review.id)}
                  className="text-text-muted hover:text-red-600"
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
          {data?.items.length === 0 && <p className="text-sm text-text-muted">No reviews found.</p>}
        </div>
      )}
    </div>
  );
}
