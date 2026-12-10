import { z } from "zod";

const timestamp = z.iso.datetime({ offset: true });

// Mirrors NotePublic in the API.
export const noteSchema = z.object({
  id: z.uuid(),
  title: z.string(),
  body: z.string(),
  created_at: timestamp,
  updated_at: timestamp,
  archived_at: timestamp.nullable(),
});
export type Note = z.infer<typeof noteSchema>;

// Mirrors NoteCreate. This helps the user; the API still validates.
export const noteInputSchema = z.object({
  title: z.string().trim().min(1, "Enter a title.").max(200, "Use 200 characters or fewer."),
  body: z.string().max(10_000, "Use 10,000 characters or fewer."),
});
export type NoteInput = z.infer<typeof noteInputSchema>;
