import { z } from "zod";

export const userSchema = z.object({
  id: z.string(),
  username: z.string(),
  role: z.enum(["admin", "member"]),
});

export type User = z.infer<typeof userSchema>;

export const credentialsSchema = z.object({ username: z.string(), password: z.string() });

export type Credentials = z.infer<typeof credentialsSchema>;

// The API applies the password rules and says why it refused one.
export const passwordResetSchema = z.object({
  token: z.string().trim(),
  new_password: z.string(),
});
export type PasswordReset = z.infer<typeof passwordResetSchema>;

export const passwordChangeSchema = z.object({
  current_password: z.string(),
  new_password: z.string(),
});
export type PasswordChange = z.infer<typeof passwordChangeSchema>;
