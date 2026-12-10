"use client";

import type { SyntheticEvent } from "react";

import { Field, FormError, SubmitButton } from "@/features/auth/components/fields";
import { useChangePassword } from "@/features/auth/queries";
import { passwordChangeSchema } from "@/features/auth/schema";

export function ChangePasswordForm() {
  const change = useChangePassword();

  function submit(event: SyntheticEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = Object.fromEntries(new FormData(form));
    change.mutate(passwordChangeSchema.parse(data), { onSuccess: () => form.reset() });
  }

  return (
    <form onSubmit={submit} className="flex flex-col gap-3">
      <Field
        label="Current password"
        name="current_password"
        type="password"
        autoComplete="current-password"
      />
      <Field label="New password" name="new_password" type="password" autoComplete="new-password" />
      <FormError error={change.error} />
      {change.isSuccess && <p role="status">Password changed.</p>}
      <SubmitButton pending={change.isPending}>Save password</SubmitButton>
    </form>
  );
}
