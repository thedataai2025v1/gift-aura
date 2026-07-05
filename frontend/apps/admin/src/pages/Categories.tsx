import type { Category } from "@giftaura/types";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import * as api from "../lib/api";

const EMPTY_FORM = { name: "", icon: "", color_hex: "#A32D2D", description: "", sort_order: 0 };

export function Categories() {
  const queryClient = useQueryClient();
  const { data: categories, isLoading } = useQuery({
    queryKey: ["admin-categories"],
    queryFn: api.fetchAdminCategories,
  });
  const [editingId, setEditingId] = useState<string | null>(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [showForm, setShowForm] = useState(false);

  const invalidate = () => queryClient.invalidateQueries({ queryKey: ["admin-categories"] });

  const createMutation = useMutation({
    mutationFn: () => api.createAdminCategory(form),
    onSuccess: () => {
      invalidate();
      setShowForm(false);
      setForm(EMPTY_FORM);
    },
  });

  const updateMutation = useMutation({
    mutationFn: () => api.updateAdminCategory(editingId!, form),
    onSuccess: () => {
      invalidate();
      setEditingId(null);
      setShowForm(false);
      setForm(EMPTY_FORM);
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteAdminCategory(id),
    onSuccess: invalidate,
  });

  const toggleActiveMutation = useMutation({
    mutationFn: (category: Category) => api.updateAdminCategory(category.id, { is_active: !category.is_active }),
    onSuccess: invalidate,
  });

  function startEdit(category: Category) {
    setEditingId(category.id);
    setForm({
      name: category.name,
      icon: category.icon,
      color_hex: category.color_hex,
      description: category.description ?? "",
      sort_order: category.sort_order,
    });
    setShowForm(true);
  }

  function startCreate() {
    setEditingId(null);
    setForm(EMPTY_FORM);
    setShowForm(true);
  }

  return (
    <div>
      <div className="mb-4 flex items-center justify-between">
        <h1 className="text-lg font-medium text-text-primary">Categories</h1>
        <button type="button" onClick={startCreate} className="rounded-md bg-brand px-3 py-1.5 text-sm text-white">
          + New category
        </button>
      </div>

      {showForm && (
        <div className="mb-4 rounded-lg border border-border bg-white p-4">
          <div className="grid grid-cols-2 gap-3">
            <input
              placeholder="Name"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="rounded-md border border-border px-3 py-2 text-sm"
            />
            <input
              placeholder="Icon (e.g. ti-cake)"
              value={form.icon}
              onChange={(e) => setForm({ ...form, icon: e.target.value })}
              className="rounded-md border border-border px-3 py-2 text-sm"
            />
            <input
              type="color"
              value={form.color_hex}
              onChange={(e) => setForm({ ...form, color_hex: e.target.value })}
              className="h-10 w-full rounded-md border border-border"
            />
            <input
              type="number"
              placeholder="Sort order"
              value={form.sort_order}
              onChange={(e) => setForm({ ...form, sort_order: Number(e.target.value) })}
              className="rounded-md border border-border px-3 py-2 text-sm"
            />
            <input
              placeholder="Description (optional)"
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              className="col-span-2 rounded-md border border-border px-3 py-2 text-sm"
            />
          </div>
          <div className="mt-3 flex gap-2">
            <button
              type="button"
              onClick={() => (editingId ? updateMutation.mutate() : createMutation.mutate())}
              className="rounded-md bg-brand px-4 py-1.5 text-sm text-white"
            >
              {editingId ? "Save changes" : "Create category"}
            </button>
            <button
              type="button"
              onClick={() => setShowForm(false)}
              className="rounded-md border border-border px-4 py-1.5 text-sm text-text-secondary"
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      {isLoading ? (
        <div className="text-sm text-text-muted">Loading…</div>
      ) : (
        <div className="overflow-hidden rounded-lg border border-border bg-white">
          <table className="w-full text-sm">
            <thead className="bg-surface-1 text-left text-xs text-text-muted">
              <tr>
                <th className="p-3">Name</th>
                <th className="p-3">Slug</th>
                <th className="p-3">Icon</th>
                <th className="p-3">Sort</th>
                <th className="p-3">Active</th>
                <th className="p-3"></th>
              </tr>
            </thead>
            <tbody>
              {categories?.map((category) => (
                <tr key={category.id} className="border-t border-border">
                  <td className="p-3">
                    <span className="inline-block h-2.5 w-2.5 rounded-full" style={{ backgroundColor: category.color_hex }} />{" "}
                    {category.name}
                  </td>
                  <td className="p-3 text-text-muted">{category.slug}</td>
                  <td className="p-3 text-text-muted">{category.icon}</td>
                  <td className="p-3 text-text-muted">{category.sort_order}</td>
                  <td className="p-3">
                    <button
                      type="button"
                      onClick={() => toggleActiveMutation.mutate(category)}
                      className={category.is_active ? "text-green-700" : "text-text-muted"}
                    >
                      {category.is_active ? "Active" : "Inactive"}
                    </button>
                  </td>
                  <td className="space-x-2 p-3 text-right">
                    <button type="button" onClick={() => startEdit(category)} className="text-brand">
                      Edit
                    </button>
                    <button
                      type="button"
                      onClick={() => deleteMutation.mutate(category.id)}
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
