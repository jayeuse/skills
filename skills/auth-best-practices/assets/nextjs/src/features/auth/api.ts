import {
  userSchema,
  type Credentials,
  type PasswordChange,
  type PasswordReset,
  type User,
} from "@/features/auth/schema";
import { apiFetch, apiSend, isStatus } from "@/lib/api";

// The session is an HttpOnly cookie: the browser sends it, and scripts cannot read it.

/** `null` means signed out. That is an answer, not an error. */
export async function getMe(signal: AbortSignal): Promise<User | null> {
  try {
    return await apiFetch("/auth/me", userSchema, { signal });
  } catch (error) {
    if (error instanceof Error && isStatus(error, 401)) return null;
    throw error;
  }
}

export const logIn = (credentials: Credentials) =>
  apiFetch("/auth/login", userSchema, { method: "POST", body: JSON.stringify(credentials) });

export const logOut = () => apiSend("/auth/logout", { method: "POST" });

export const setPassword = (reset: PasswordReset) =>
  apiSend("/auth/reset", { method: "POST", body: JSON.stringify(reset) });

export const changePassword = (change: PasswordChange) =>
  apiSend("/auth/password", { method: "POST", body: JSON.stringify(change) });
