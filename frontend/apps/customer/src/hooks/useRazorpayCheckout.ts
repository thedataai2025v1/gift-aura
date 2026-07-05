import type { RazorpayOrderResponse } from "@giftaura/types";

declare global {
  interface Window {
    Razorpay: new (options: Record<string, unknown>) => { open: () => void };
  }
}

const SCRIPT_URL = "https://checkout.razorpay.com/v1/checkout.js";

function loadRazorpayScript(): Promise<void> {
  if (window.Razorpay) return Promise.resolve();
  return new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.src = SCRIPT_URL;
    script.onload = () => resolve();
    script.onerror = () => reject(new Error("Failed to load Razorpay checkout script"));
    document.body.appendChild(script);
  });
}

export interface RazorpaySuccessPayload {
  razorpay_order_id: string;
  razorpay_payment_id: string;
  razorpay_signature: string;
}

export async function openRazorpayCheckout(
  order: RazorpayOrderResponse,
  customerName: string,
  customerEmail: string,
  onSuccess: (payload: RazorpaySuccessPayload) => void,
  onDismiss: () => void,
): Promise<void> {
  await loadRazorpayScript();

  const razorpay = new window.Razorpay({
    key: order.razorpay_key_id,
    amount: order.amount_paise,
    currency: order.currency,
    name: "GiftAura",
    description: `Order ${order.order_number}`,
    order_id: order.razorpay_order_id,
    prefill: { name: customerName, email: customerEmail },
    theme: { color: "#A32D2D" },
    handler: (response: RazorpaySuccessPayload) => onSuccess(response),
    modal: { ondismiss: onDismiss },
  });
  razorpay.open();
}
