import type { NoteListParams } from "@/features/note/list-params";
import { noteSchema, type NoteInput } from "@/features/note/schema";
import { apiFetch, apiSend } from "@/lib/api";
import { PAGE_SIZE, pageSchema } from "@/lib/page";

export function listNotes({ q, show, sort, page }: NoteListParams, signal?: AbortSignal) {
  const offset = (page - 1) * PAGE_SIZE;
  const query = new URLSearchParams({
    limit: String(PAGE_SIZE),
    offset: String(offset),
    sort,
  });
  if (q) query.set("q", q);
  if (show !== "all") query.set("archived", String(show === "archived"));
  return apiFetch(`/notes?${query.toString()}`, pageSchema(noteSchema), { signal });
}

const notePath = (id: string) => `/notes/${encodeURIComponent(id)}`;

export const getNote = (id: string, signal?: AbortSignal) =>
  apiFetch(notePath(id), noteSchema, { signal });

export const createNote = (input: NoteInput) =>
  apiFetch("/notes", noteSchema, { method: "POST", body: JSON.stringify(input) });

/** Send only the fields that changed. The API rejects `null` for required fields. */
export const updateNote = (id: string, changes: Partial<NoteInput>) =>
  apiFetch(notePath(id), noteSchema, { method: "PATCH", body: JSON.stringify(changes) });

export const archiveNote = (id: string) =>
  apiFetch(`${notePath(id)}/archive`, noteSchema, { method: "POST" });

export const deleteNote = (id: string) => apiSend(notePath(id), { method: "DELETE" });
