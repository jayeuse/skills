"use client";

import type { SyntheticEvent } from "react";

import { Field, FormError, SubmitButton } from "@/features/auth/components/fields";
import { useSetPassword } from "@/features/auth/queries";
import { passwordResetSchema } from "@/features/auth/schema";

type Props = { onSaved: () => void; onCancel: () => void };

export function SetPasswordForm({ onSaved, onCancel }: Props) {
  const setPassword = useSetPassword();

  function submit(event: SyntheticEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(event.currentTarget));
    setPassword.mutate(passwordResetSchema.parse(data), { onSuccess: onSaved });
  }

  return (
    <main className="mx-auto flex max-w-sm flex-col gap-4 p-6">
      <h1 className="text-xl font-semibold">Set your password</h1>
      <form onSubmit={submit} className="flex flex-col gap-3">
        {/* Typed or pasted, never in the address: URLs end up in logs and history. */}
        <Field label="One-time code" name="token" autoComplete="off" />
        <Field
          label="New password"
          name="new_password"
          type="password"
          autoComplete="new-password"
        />
        <FormError error={setPassword.error} />
        <SubmitButton pending={setPassword.isPending}>Save password</SubmitButton>
      </form>
      <button type="button" className="self-start text-sm underline" onClick={onCancel}>
        Back to sign in
      </button>
    </main>
  );
}
