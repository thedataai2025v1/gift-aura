import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import * as api from "../lib/api";

export function ProductForm() {
  const { id } = useParams();
  const isEditing = !!id && id !== "new";
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data: product } = useQuery({
    queryKey: ["admin-product", id],
    queryFn: () => api.fetchAdminProduct(id!),
    enabled: isEditing,
  });
  const { data: categories } = useQuery({ queryKey: ["admin-categories"], queryFn: api.fetchAdminCategories });
  const { data: tags } = useQuery({ queryKey: ["tags"], queryFn: api.fetchTags });

  const [form, setForm] = useState({
    category_id: "",
    name: "",
    sku: "",
    description: "",
    base_price: 0,
    compare_at_price: "" as number | "",
    stock_quantity: 0,
    is_active: true,
    is_featured: false,
    tag_ids: [] as string[],
  });

  useEffect(() => {
    if (product) {
      setForm({
        category_id: product.category.id,
        name: product.name,
        sku: product.sku,
        description: product.description,
        base_price: product.base_price,
        compare_at_price: product.compare_at_price ?? "",
        stock_quantity: product.stock_quantity,
        is_active: product.is_active,
        is_featured: product.is_featured,
        tag_ids: product.tags.map((t) => t.id),
      });
    }
  }, [product]);

  const invalidateProducts = () => queryClient.invalidateQueries({ queryKey: ["admin-products"] });

  const saveMutation = useMutation({
    mutationFn: async () => {
      const payload = {
        category_id: form.category_id,
        name: form.name,
        sku: form.sku,
        description: form.description,
        base_price: Number(form.base_price),
        compare_at_price: form.compare_at_price === "" ? null : Number(form.compare_at_price),
        stock_quantity: Number(form.stock_quantity),
        is_active: form.is_active,
        is_featured: form.is_featured,
        tag_ids: form.tag_ids,
      };
      if (isEditing) return api.updateAdminProduct(id!, payload);
      return api.createAdminProduct(payload);
    },
    onSuccess: (saved) => {
      invalidateProducts();
      if (!isEditing) navigate(`/products/${saved.id}`);
      else queryClient.invalidateQueries({ queryKey: ["admin-product", id] });
    },
  });

  const uploadMutation = useMutation({
    mutationFn: (file: File) => api.uploadProductImage(id!, file),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-product", id] }),
  });

  const deleteImageMutation = useMutation({
    mutationFn: (imageId: string) => api.deleteProductImage(id!, imageId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-product", id] }),
  });

  const setPrimaryMutation = useMutation({
    mutationFn: (imageId: string) => api.setPrimaryProductImage(id!, imageId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-product", id] }),
  });

  const deleteMutation = useMutation({
    mutationFn: () => api.deleteAdminProduct(id!),
    onSuccess: () => {
      invalidateProducts();
      navigate("/products");
    },
  });

  function toggleTag(tagId: string) {
    setForm((f) => ({
      ...f,
      tag_ids: f.tag_ids.includes(tagId) ? f.tag_ids.filter((t) => t !== tagId) : [...f.tag_ids, tagId],
    }));
  }

  return (
    <div className="max-w-2xl">
      <h1 className="mb-4 text-lg font-medium text-text-primary">
        {isEditing ? "Edit product" : "New product"}
      </h1>

      <div className="space-y-3 rounded-lg border border-border bg-white p-5">
        <div className="grid grid-cols-2 gap-3">
          <Field label="Name" id="product-name">
            <input
              id="product-name"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="input"
            />
          </Field>
          <Field label="SKU" id="product-sku">
            <input
              id="product-sku"
              value={form.sku}
              onChange={(e) => setForm({ ...form, sku: e.target.value })}
              className="input"
            />
          </Field>
        </div>

        <Field label="Category" id="product-category">
          <select
            id="product-category"
            value={form.category_id}
            onChange={(e) => setForm({ ...form, category_id: e.target.value })}
            className="input"
          >
            <option value="">Select a category</option>
            {categories?.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </Field>

        <Field label="Description" id="product-description">
          <textarea
            id="product-description"
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            className="input"
            rows={3}
          />
        </Field>

        <div className="grid grid-cols-3 gap-3">
          <Field label="Price (₹)" id="product-price">
            <input
              id="product-price"
              type="number"
              value={form.base_price}
              onChange={(e) => setForm({ ...form, base_price: Number(e.target.value) })}
              className="input"
            />
          </Field>
          <Field label="Compare-at price (₹)" id="product-compare-price">
            <input
              id="product-compare-price"
              type="number"
              value={form.compare_at_price}
              onChange={(e) => setForm({ ...form, compare_at_price: e.target.value === "" ? "" : Number(e.target.value) })}
              className="input"
            />
          </Field>
          <Field label="Stock quantity" id="product-stock">
            <input
              id="product-stock"
              type="number"
              value={form.stock_quantity}
              onChange={(e) => setForm({ ...form, stock_quantity: Number(e.target.value) })}
              className="input"
            />
          </Field>
        </div>

        <div className="flex gap-4 text-sm">
          <label className="flex items-center gap-1.5">
            <input
              type="checkbox"
              checked={form.is_active}
              onChange={(e) => setForm({ ...form, is_active: e.target.checked })}
            />
            Active
          </label>
          <label className="flex items-center gap-1.5">
            <input
              type="checkbox"
              checked={form.is_featured}
              onChange={(e) => setForm({ ...form, is_featured: e.target.checked })}
            />
            Featured
          </label>
        </div>

        <Field label="Tags">
          <div className="flex flex-wrap gap-2">
            {tags?.map((tag) => (
              <button
                key={tag.id}
                type="button"
                onClick={() => toggleTag(tag.id)}
                className={`rounded-full border px-2.5 py-1 text-xs ${
                  form.tag_ids.includes(tag.id)
                    ? "border-brand bg-brand-light text-brand"
                    : "border-border text-text-secondary"
                }`}
              >
                {tag.name}
              </button>
            ))}
          </div>
        </Field>

        {isEditing && product && (
          <Field label="Images">
            <div className="mb-2 flex flex-wrap gap-2">
              {product.images.map((img) => (
                <div key={img.id} className="relative h-16 w-16 overflow-hidden rounded border border-border">
                  <img src={img.url} alt="" className="h-full w-full object-cover" />
                  {img.is_primary && (
                    <span className="absolute left-0 top-0 bg-brand px-1 text-[9px] text-white">Primary</span>
                  )}
                  <div className="absolute bottom-0 flex w-full justify-center gap-1 bg-black/60 py-0.5">
                    {!img.is_primary && (
                      <button
                        type="button"
                        onClick={() => setPrimaryMutation.mutate(img.id)}
                        className="text-[9px] text-white"
                      >
                        Set primary
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={() => deleteImageMutation.mutate(img.id)}
                      className="text-[9px] text-white"
                    >
                      Delete
                    </button>
                  </div>
                </div>
              ))}
            </div>
            <input
              type="file"
              accept="image/*"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) uploadMutation.mutate(file);
                e.target.value = "";
              }}
              className="text-xs"
            />
          </Field>
        )}

        <div className="flex justify-between pt-2">
          <button
            type="button"
            onClick={() => saveMutation.mutate()}
            disabled={saveMutation.isPending}
            className="rounded-md bg-brand px-4 py-2 text-sm text-white disabled:opacity-60"
          >
            {saveMutation.isPending ? "Saving…" : "Save product"}
          </button>
          {isEditing && (
            <button
              type="button"
              onClick={() => deleteMutation.mutate()}
              className="rounded-md border border-red-300 px-4 py-2 text-sm text-red-600"
            >
              Delete product
            </button>
          )}
        </div>
        {saveMutation.isError && <p className="text-xs text-red-600">Could not save product.</p>}
      </div>
    </div>
  );
}

function Field({ label, id, children }: { label: string; id?: string; children: React.ReactNode }) {
  return (
    <div>
      <label htmlFor={id} className="mb-1 block text-xs text-text-secondary">
        {label}
      </label>
      {children}
    </div>
  );
}
