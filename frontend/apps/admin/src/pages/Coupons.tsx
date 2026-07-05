import type { AdminCoupon, DiscountType } from "@giftaura/types";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import * as api from "../lib/api";

function defaultWindow() {
  const now = new Date();
  const in30Days = new Date(now.getTime() + 30 * 24 * 60 * 60 * 1000);
  return { valid_from: now.toISOString().slice(0, 10), valid_until: in30Days.toISOString().slice(0, 10) };
}

const EMPTY_FORM = {
  code: "",
  description: "",
  discount_type: "percent" as DiscountType,
  discount_value: 10,
  min_order_value: 0,
  usage_limit_per_user: 1,
  ...defaultWindow(),
};

export function Coupons() {
  const queryClient = useQueryClient();
  const { data: coupons, isLoading } = useQuery({ queryKey: ["admin-coupons"], queryFn: api.fetchAdminCoupons });
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(EMPTY_FORM);

  const invalidate = () => queryClient.invalidateQueries({ queryKey: ["admin-coupons"] });

  const createMutation = useMutation({
    mutationFn: () =>
      api.createAdminCoupon({
        ...form,
        valid_from: new Date(form.valid_from).toISOString(),
        valid_until: new Date(form.valid_until).toISOString(),
      }),
    onSuccess: () => {
      invalidate();
      setShowForm(false);
      setForm(EMPTY_FORM);
    },
  });

  const toggleActiveMutation = useMutation({
    mutationFn: (coupon: AdminCoupon) => api.updateAdminCoupon(coupon.id, { is_active: !coupon.is_active }),
    onSuccess: invalidate,
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteAdminCoupon(id),
    onSuccess: invalidate,
  });

  return (
    <div>
      <div className="mb-4 flex items-center justify-between">
        <h1 className="text-lg font-medium text-text-primary">Coupons</h1>
        <button
          type="button"
          onClick={() => setShowForm((v) => !v)}
          className="rounded-md bg-brand px-3 py-1.5 text-sm text-white"
        >
          {showForm ? "Cancel" : "+ New coupon"}
        </button>
      </div>

      {showForm && (
        <div className="mb-4 rounded-lg border border-border bg-white p-4">
          <div className="grid grid-cols-2 gap-3">
            <input
              placeholder="Code (e.g. GIFT10)"
              value={form.code}
              onChange={(e) => setForm({ ...form, code: e.target.value })}
              className="rounded-md border border-border px-3 py-2 text-sm uppercase"
            />
            <select
              value={form.discount_type}
              onChange={(e) => setForm({ ...form, discount_type: e.target.value as DiscountType })}
              className="rounded-md border border-border px-3 py-2 text-sm"
            >
              <option value="percent">Percent off</option>
              <option value="flat">Flat amount off</option>
            </select>
            <input
              type="number"
              placeholder="Discount value"
              value={form.discount_value}
              onChange={(e) => setForm({ ...form, discount_value: Number(e.target.value) })}
              className="rounded-md border border-border px-3 py-2 text-sm"
            />
            <input
              type="number"
              placeholder="Minimum order value"
              value={form.min_order_value}
              onChange={(e) => setForm({ ...form, min_order_value: Number(e.target.value) })}
              className="rounded-md border border-border px-3 py-2 text-sm"
            />
            <label className="text-xs text-text-secondary">
              Valid from
              <input
                type="date"
                value={form.valid_from}
                onChange={(e) => setForm({ ...form, valid_from: e.target.value })}
                className="mt-1 w-full rounded-md border border-border px-3 py-2 text-sm"
              />
            </label>
            <label className="text-xs text-text-secondary">
              Valid until
              <input
                type="date"
                value={form.valid_until}
                onChange={(e) => setForm({ ...form, valid_until: e.target.value })}
                className="mt-1 w-full rounded-md border border-border px-3 py-2 text-sm"
              />
            </label>
            <input
              placeholder="Description (optional)"
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              className="col-span-2 rounded-md border border-border px-3 py-2 text-sm"
            />
          </div>
          <button
            type="button"
            onClick={() => createMutation.mutate()}
            className="mt-3 rounded-md bg-brand px-4 py-1.5 text-sm text-white"
          >
            Create coupon
          </button>
          {createMutation.isError && <p className="mt-2 text-xs text-red-600">Could not create coupon.</p>}
        </div>
      )}

      {isLoading ? (
        <div className="text-sm text-text-muted">Loading…</div>
      ) : (
        <div className="overflow-hidden rounded-lg border border-border bg-white">
          <table className="w-full text-sm">
            <thead className="bg-surface-1 text-left text-xs text-text-muted">
              <tr>
                <th className="p-3">Code</th>
                <th className="p-3">Discount</th>
                <th className="p-3">Min order</th>
                <th className="p-3">Valid until</th>
                <th className="p-3">Active</th>
                <th className="p-3"></th>
              </tr>
            </thead>
            <tbody>
              {coupons?.map((coupon) => (
                <tr key={coupon.id} className="border-t border-border">
                  <td className="p-3 font-medium">{coupon.code}</td>
                  <td className="p-3">
                    {coupon.discount_type === "percent" ? `${coupon.discount_value}%` : `₹${coupon.discount_value}`}
                  </td>
                  <td className="p-3 text-text-muted">₹{coupon.min_order_value}</td>
                  <td className="p-3 text-text-muted">
                    {new Date(coupon.valid_until).toLocaleDateString("en-IN")}
                  </td>
                  <td className="p-3">
                    <button
                      type="button"
                      onClick={() => toggleActiveMutation.mutate(coupon)}
                      className={coupon.is_active ? "text-green-700" : "text-text-muted"}
                    >
                      {coupon.is_active ? "Active" : "Inactive"}
                    </button>
                  </td>
                  <td className="p-3 text-right">
                    <button
                      type="button"
                      onClick={() => deleteMutation.mutate(coupon.id)}
                      className="text-text-muted hover:text-red-600"
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
