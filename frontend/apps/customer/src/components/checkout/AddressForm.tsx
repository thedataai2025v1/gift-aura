import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

const addressSchema = z.object({
  first_name: z.string().min(1, "Required"),
  last_name: z.string().min(1, "Required"),
  phone: z.string().min(8, "Enter a valid phone number"),
  line1: z.string().min(1, "Required"),
  line2: z.string().optional(),
  city: z.string().min(1, "Required"),
  state: z.string().min(1, "Required"),
  pincode: z.string().regex(/^\d{6}$/, "PIN code must be 6 digits"),
});

export type AddressFormValues = z.infer<typeof addressSchema>;

export function AddressForm({
  onSubmit,
  isSubmitting,
}: {
  onSubmit: (values: AddressFormValues) => void;
  isSubmitting?: boolean;
}) {
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<AddressFormValues>({ resolver: zodResolver(addressSchema) });

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-2.5">
      <div className="grid grid-cols-2 gap-2.5">
        <Field label="First name" error={errors.first_name?.message}>
          <input {...register("first_name")} className="w-full rounded-md border border-border px-3 py-2 text-sm" placeholder="Rahul" />
        </Field>
        <Field label="Last name" error={errors.last_name?.message}>
          <input {...register("last_name")} className="w-full rounded-md border border-border px-3 py-2 text-sm" placeholder="Sharma" />
        </Field>
      </div>
      <Field label="Phone number" error={errors.phone?.message}>
        <input {...register("phone")} className="w-full rounded-md border border-border px-3 py-2 text-sm" placeholder="+91 98765 43210" />
      </Field>
      <Field label="Address" error={errors.line1?.message}>
        <input {...register("line1")} className="w-full rounded-md border border-border px-3 py-2 text-sm" placeholder="Flat / House no, Street" />
      </Field>
      <Field label="Address line 2 (optional)">
        <input {...register("line2")} className="w-full rounded-md border border-border px-3 py-2 text-sm" />
      </Field>
      <div className="grid grid-cols-2 gap-2.5">
        <Field label="City" error={errors.city?.message}>
          <input {...register("city")} className="w-full rounded-md border border-border px-3 py-2 text-sm" placeholder="Nellore" />
        </Field>
        <Field label="PIN code" error={errors.pincode?.message}>
          <input {...register("pincode")} className="w-full rounded-md border border-border px-3 py-2 text-sm" placeholder="524002" />
        </Field>
      </div>
      <Field label="State" error={errors.state?.message}>
        <input {...register("state")} className="w-full rounded-md border border-border px-3 py-2 text-sm" placeholder="Andhra Pradesh" />
      </Field>
      <button
        type="submit"
        disabled={isSubmitting}
        className="w-full rounded-md border border-brand py-2 text-sm text-brand disabled:opacity-60"
      >
        {isSubmitting ? "Saving…" : "Save address"}
      </button>
    </form>
  );
}

function Field({ label, error, children }: { label: string; error?: string; children: React.ReactNode }) {
  return (
    <div>
      <div className="mb-1 text-[11px] text-text-secondary">{label}</div>
      {children}
      {error && <div className="mt-0.5 text-[11px] text-red-600">{error}</div>}
    </div>
  );
}
