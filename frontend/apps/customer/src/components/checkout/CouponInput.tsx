import { useState } from "react";

import { validateCoupon } from "../../lib/api";
import type { CouponValidateResponse } from "@giftaura/types";

export function CouponInput({
  subtotal,
  onApplied,
}: {
  subtotal: number;
  onApplied: (result: CouponValidateResponse | null) => void;
}) {
  const [code, setCode] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [applied, setApplied] = useState<CouponValidateResponse | null>(null);
  const [isChecking, setIsChecking] = useState(false);

  async function handleApply() {
    if (!code.trim()) return;
    setIsChecking(true);
    setError(null);
    try {
      const result = await validateCoupon(code.trim(), subtotal);
      setApplied(result);
      onApplied(result);
    } catch {
      setApplied(null);
      onApplied(null);
      setError("Invalid or expired coupon code");
    } finally {
      setIsChecking(false);
    }
  }

  function handleRemove() {
    setApplied(null);
    setCode("");
    setError(null);
    onApplied(null);
  }

  if (applied) {
    return (
      <div className="my-2.5 flex items-center justify-between rounded-md bg-green-50 px-3 py-2 text-xs text-green-700">
        <span>
          Coupon <strong>{applied.code}</strong> applied — ₹{applied.discount_amount.toLocaleString("en-IN")} off
        </span>
        <button type="button" onClick={handleRemove} className="text-green-800 underline">
          Remove
        </button>
      </div>
    );
  }

  return (
    <div className="my-2.5">
      <div className="flex gap-1.5">
        <input
          value={code}
          onChange={(e) => setCode(e.target.value)}
          placeholder="Enter coupon code"
          className="flex-1 rounded-md border border-border px-3 py-2 text-sm"
        />
        <button
          type="button"
          onClick={handleApply}
          disabled={isChecking}
          className="rounded-md border border-brand px-3 py-2 text-xs text-brand disabled:opacity-60"
        >
          {isChecking ? "Checking…" : "Apply"}
        </button>
      </div>
      {error && <div className="mt-1 text-[11px] text-red-600">{error}</div>}
    </div>
  );
}
