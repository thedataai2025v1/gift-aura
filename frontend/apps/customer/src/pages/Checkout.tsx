import type { CouponValidateResponse } from "@giftaura/types";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { AddressForm, type AddressFormValues } from "../components/checkout/AddressForm";
import { CouponInput } from "../components/checkout/CouponInput";
import { useCart } from "../hooks/useCart";
import { openRazorpayCheckout } from "../hooks/useRazorpayCheckout";
import * as api from "../lib/api";
import { useAuthStore } from "../store/authStore";

type PaymentMethod = "razorpay" | "cod";

export function Checkout() {
  const user = useAuthStore((s) => s.user);
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { data: cart } = useCart();
  const { data: addresses, refetch: refetchAddresses } = useQuery({
    queryKey: ["addresses"],
    queryFn: api.fetchAddresses,
    enabled: !!user,
  });

  const [selectedAddressId, setSelectedAddressId] = useState<string | null>(null);
  const [showNewAddress, setShowNewAddress] = useState(false);
  const [paymentMethod, setPaymentMethod] = useState<PaymentMethod>("razorpay");
  const [coupon, setCoupon] = useState<CouponValidateResponse | null>(null);
  const [isPlacingOrder, setIsPlacingOrder] = useState(false);
  const [orderError, setOrderError] = useState<string | null>(null);

  const activeAddressId = selectedAddressId ?? addresses?.find((a) => a.is_default)?.id ?? addresses?.[0]?.id ?? null;

  if (!user) {
    return (
      <div className="px-8 py-12 text-center">
        <p className="mb-3 text-sm text-text-secondary">Please login to checkout.</p>
        <Link to="/login" className="rounded-md bg-brand px-4 py-2 text-sm text-white">
          Login
        </Link>
      </div>
    );
  }

  if (!cart || cart.items.length === 0) {
    return (
      <div className="px-8 py-12 text-center">
        <p className="mb-3 text-sm text-text-secondary">Your cart is empty.</p>
        <Link to="/" className="rounded-md bg-brand px-4 py-2 text-sm text-white">
          Continue shopping
        </Link>
      </div>
    );
  }

  const shippingFee = cart.subtotal >= 999 ? 0 : 49;
  const discountAmount = coupon?.discount_amount ?? 0;
  const total = Math.max(0, cart.subtotal + shippingFee - discountAmount);

  async function handleSaveAddress(values: AddressFormValues) {
    const address = await api.createAddress(values);
    await refetchAddresses();
    setSelectedAddressId(address.id);
    setShowNewAddress(false);
  }

  async function handlePlaceOrder() {
    if (!user) return;
    if (!activeAddressId) {
      setOrderError("Please add a delivery address");
      return;
    }
    setOrderError(null);
    setIsPlacingOrder(true);

    try {
      if (paymentMethod === "cod") {
        const order = await api.checkoutCod(activeAddressId, coupon?.code);
        await queryClient.invalidateQueries({ queryKey: ["cart"] });
        navigate(`/order-confirmation/${order.order_number}`);
        return;
      }

      const razorpayOrder = await api.createRazorpayOrder(activeAddressId, coupon?.code);
      await openRazorpayCheckout(
        razorpayOrder,
        user.full_name,
        user.email,
        async (payload) => {
          const order = await api.verifyRazorpayPayment(payload);
          await queryClient.invalidateQueries({ queryKey: ["cart"] });
          navigate(`/order-confirmation/${order.order_number}`);
        },
        () => setOrderError("Payment was cancelled"),
      );
    } catch {
      setOrderError("Could not place your order. Please try again.");
    } finally {
      setIsPlacingOrder(false);
    }
  }

  return (
    <div className="grid grid-cols-1 gap-0 sm:grid-cols-[1fr_340px]">
      <div className="border-r border-border p-5">
        <h2 className="mb-2 border-b border-border pb-1.5 text-sm font-medium text-text-primary">
          Delivery address
        </h2>

        {addresses && addresses.length > 0 && !showNewAddress && (
          <div className="mb-3 space-y-2">
            {addresses.map((address) => (
              <label
                key={address.id}
                className="flex cursor-pointer items-start gap-2 rounded-md border border-border p-2.5 text-sm has-[:checked]:border-brand"
              >
                <input
                  type="radio"
                  name="address"
                  checked={activeAddressId === address.id}
                  onChange={() => setSelectedAddressId(address.id)}
                  className="mt-0.5"
                />
                <span>
                  {address.first_name} {address.last_name} — {address.line1}, {address.city}, {address.state}{" "}
                  {address.pincode}
                </span>
              </label>
            ))}
            <button type="button" onClick={() => setShowNewAddress(true)} className="text-xs text-brand">
              + Add a new address
            </button>
          </div>
        )}

        {(!addresses || addresses.length === 0 || showNewAddress) && (
          <AddressForm onSubmit={handleSaveAddress} />
        )}

        <h2 className="mb-2 mt-5 border-b border-border pb-1.5 text-sm font-medium text-text-primary">
          Payment method
        </h2>
        <div className="grid grid-cols-2 gap-2">
          <button
            type="button"
            onClick={() => setPaymentMethod("razorpay")}
            className={`rounded-md border p-2 text-center text-xs ${
              paymentMethod === "razorpay" ? "border-2 border-brand text-brand" : "border-border text-text-secondary"
            }`}
          >
            UPI / Cards
          </button>
          <button
            type="button"
            onClick={() => setPaymentMethod("cod")}
            className={`rounded-md border p-2 text-center text-xs ${
              paymentMethod === "cod" ? "border-2 border-brand text-brand" : "border-border text-text-secondary"
            }`}
          >
            Cash on delivery
          </button>
        </div>
        <p className="mt-2.5 text-center text-[11px] text-text-muted">
          Powered by Razorpay — UPI, Cards, Net banking, Wallets
        </p>
      </div>

      <div className="bg-surface-1 p-5">
        <div className="mb-3 text-sm font-medium">Order summary ({cart.items.length} items)</div>
        {cart.items.map((item) => (
          <div key={item.id} className="flex items-center justify-between border-b border-border py-2 text-sm">
            <span className="text-text-primary">
              {item.product.name} × {item.quantity}
            </span>
            <span className="font-medium">₹{item.line_total.toLocaleString("en-IN")}</span>
          </div>
        ))}

        <CouponInput subtotal={cart.subtotal} onApplied={setCoupon} />

        <div className="mt-2.5 space-y-1 text-sm">
          <div className="flex justify-between text-text-secondary">
            <span>Subtotal</span>
            <span>₹{cart.subtotal.toLocaleString("en-IN")}</span>
          </div>
          <div className="flex justify-between text-text-secondary">
            <span>Shipping</span>
            <span className={shippingFee === 0 ? "text-green-700" : ""}>
              {shippingFee === 0 ? "Free" : `₹${shippingFee}`}
            </span>
          </div>
          {discountAmount > 0 && (
            <div className="flex justify-between text-green-700">
              <span>Discount ({coupon?.code})</span>
              <span>−₹{discountAmount.toLocaleString("en-IN")}</span>
            </div>
          )}
          <div className="flex justify-between border-t border-border pt-2 text-base font-medium">
            <span>Total</span>
            <span>₹{total.toLocaleString("en-IN")}</span>
          </div>
        </div>

        {orderError && <p className="mt-2 text-xs text-red-600">{orderError}</p>}

        <button
          type="button"
          onClick={handlePlaceOrder}
          disabled={isPlacingOrder}
          className="mt-3 w-full rounded-md bg-brand py-2.5 text-sm text-white disabled:opacity-60"
        >
          {isPlacingOrder ? "Placing order…" : `Place order — ₹${total.toLocaleString("en-IN")}`}
        </button>
      </div>
    </div>
  );
}
