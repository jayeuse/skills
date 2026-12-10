import type { InputHTMLAttributes, ReactNode } from "react";

type FieldProps = InputHTMLAttributes<HTMLInputElement> & { label: string };

export function Field({ label, ...input }: FieldProps) {
  return (
    <label className="flex flex-col gap-1">
      {label}
      <input required className="rounded-md border px-3 py-2" {...input} />
    </label>
  );
}

export function FormError({ error }: { error: Error | null }) {
  if (!error) return null;
  return (
    <p role="alert" className="text-danger text-sm">
      {error.message}
    </p>
  );
}

export function SubmitButton({ pending, children }: { pending: boolean; children: ReactNode }) {
  return (
    <button
      type="submit"
      disabled={pending}
      className="self-start rounded-md border px-4 py-2 disabled:opacity-50"
    >
      {children}
    </button>
  );
}
