import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import * as api from "../lib/api";
import { useAuthStore } from "../store/authStore";

export const CART_QUERY_KEY = ["cart"];

export function useCart() {
  const user = useAuthStore((s) => s.user);
  return useQuery({
    queryKey: CART_QUERY_KEY,
    queryFn: api.fetchCart,
    enabled: !!user,
  });
}

export function useAddToCart() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ productId, quantity = 1 }: { productId: string; quantity?: number }) =>
      api.addCartItem(productId, quantity),
    onSuccess: (cart) => queryClient.setQueryData(CART_QUERY_KEY, cart),
  });
}

export function useUpdateCartItem() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ itemId, quantity }: { itemId: string; quantity: number }) =>
      api.updateCartItem(itemId, quantity),
    onSuccess: (cart) => queryClient.setQueryData(CART_QUERY_KEY, cart),
  });
}

export function useRemoveCartItem() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (itemId: string) => api.removeCartItem(itemId),
    onSuccess: (cart) => queryClient.setQueryData(CART_QUERY_KEY, cart),
  });
}
