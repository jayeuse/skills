"use client";

import { useState, type SyntheticEvent } from "react";

import { Field, FormError, SubmitButton } from "@/features/auth/components/fields";
import { SetPasswordForm } from "@/features/auth/components/set-password-form";
import { useLogIn } from "@/features/auth/queries";
import { credentialsSchema } from "@/features/auth/schema";

export function LoginForm() {
  const logIn = useLogIn();
  // A new user, or one with a forgotten password, arrives with a one-time code.
  const [view, setView] = useState<"sign-in" | "code" | "saved">("sign-in");

  function submit(event: SyntheticEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(event.currentTarget));
    logIn.mutate(credentialsSchema.parse(data));
  }

  if (view === "code") {
    return <SetPasswordForm onSaved={() => setView("saved")} onCancel={() => setView("sign-in")} />;
  }

  return (
    <main className="mx-auto flex max-w-sm flex-col gap-4 p-6">
      <h1 className="text-xl font-semibold">Sign in</h1>
      {view === "saved" && <p role="status">Password saved. Sign in.</p>}
      <form onSubmit={submit} className="flex flex-col gap-3">
        <Field label="Username" name="username" autoComplete="username" />
        <Field label="Password" name="password" type="password" autoComplete="current-password" />
        <FormError error={logIn.error} />
        <SubmitButton pending={logIn.isPending}>Sign in</SubmitButton>
      </form>
      <button
        type="button"
        className="self-start text-sm underline"
        onClick={() => setView("code")}
      >
        I have a one-time code
      </button>
    </main>
  );
}
