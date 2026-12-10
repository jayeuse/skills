import { z } from "zod";

import type { FieldErrors } from "@/features/note/components/note-fields";
import { noteInputSchema, type NoteInput } from "@/features/note/schema";
import { ApiError } from "@/lib/api";

export function readNoteForm(form: HTMLFormElement): { data: NoteInput } | { errors: FieldErrors } {
  const parsed = noteInputSchema.safeParse(Object.fromEntries(new FormData(form)));
  if (parsed.success) return { data: parsed.data };
  const { title, body } = z.flattenError(parsed.error).fieldErrors;
  return { errors: { title: title?.[0], body: body?.[0] } };
}

/** Client errors first, then the API's field errors, then one message for the rest. */
export function formErrors(local: FieldErrors, error: Error | null) {
  const api = error instanceof ApiError ? error : null;
  const fields = { title: local.title ?? api?.fields.title, body: local.body ?? api?.fields.body };
  const general =
    error && !fields.title && !fields.body ? (api?.message ?? "The note was not saved.") : null;
  return { fields, general };
}
