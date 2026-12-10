import { noteSchema, type NoteInput } from "@/features/note/schema";
import { apiFetch, apiSend } from "@/lib/api";
import { PAGE_SIZE, pageSchema } from "@/lib/page";

export const listNotes = (offset: number, signal?: AbortSignal) =>
  apiFetch(`/notes?limit=${PAGE_SIZE}&offset=${offset}`, pageSchema(noteSchema), { signal });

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
