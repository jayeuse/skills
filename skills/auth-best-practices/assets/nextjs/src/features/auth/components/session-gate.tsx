"use client";

import { useQuery } from "@tanstack/react-query";
import { useState, type ReactNode } from "react";

import { ChangePasswordForm } from "@/features/auth/components/change-password-form";
import { LoginForm } from "@/features/auth/components/login-form";
import { meQuery, useDropDataOfPreviousUser, useLogOut } from "@/features/auth/queries";

/**
 * Shows the sign-in form only once the API says "signed out". Until then the page
 * renders as usual: no "checking your session" screen. This hides nothing secret;
 * the API refuses every request without a session.
 */
export function SessionGate({ children }: { children: ReactNode }) {
  const me = useQuery(meQuery);
  const logOut = useLogOut();
  const [changing, setChanging] = useState(false);
  useDropDataOfPreviousUser(me.data?.id);

  if (me.data === null) return <LoginForm />;

  return (
    <>
      {me.data && (
        // Laid over the top corner, so full-height pages keep their size.
        <header className="absolute top-6 right-6 z-10 flex gap-3 text-sm">
          <span>{me.data.username}</span>
          <button
            type="button"
            className="underline"
            aria-expanded={changing}
            onClick={() => setChanging(!changing)}
          >
            Change password
          </button>
          <button
            type="button"
            className="underline disabled:opacity-50"
            disabled={logOut.isPending}
            onClick={() => {
              setChanging(false);
              logOut.mutate();
            }}
          >
            Sign out
          </button>
          {changing && (
            <div className="bg-white dark:bg-neutral-950 absolute top-8 right-0 w-72 rounded-md border p-4 shadow-lg">
              <ChangePasswordForm />
            </div>
          )}
        </header>
      )}
      {children}
    </>
  );
}
