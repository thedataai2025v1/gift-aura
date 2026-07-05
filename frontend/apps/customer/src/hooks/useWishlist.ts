import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import * as api from "../lib/api";
import { useAuthStore } from "../store/authStore";

export const WISHLIST_QUERY_KEY = ["wishlist"];

export function useWishlist() {
  const user = useAuthStore((s) => s.user);
  return useQuery({
    queryKey: WISHLIST_QUERY_KEY,
    queryFn: api.fetchWishlist,
    enabled: !!user,
  });
}

export function useAddToWishlist() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (productId: string) => api.addToWishlist(productId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: WISHLIST_QUERY_KEY }),
  });
}

export function useRemoveFromWishlist() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (productId: string) => api.removeFromWishlist(productId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: WISHLIST_QUERY_KEY }),
  });
}
