import { keepPreviousData, queryOptions, useMutation, useQueryClient } from "@tanstack/react-query";

import {
  archiveNote,
  createNote,
  deleteNote,
  getNote,
  listNotes,
  updateNote,
} from "@/features/note/api";
import type { NoteListParams } from "@/features/note/list-params";
import type { Note, NoteInput } from "@/features/note/schema";

export const noteKeys = {
  all: ["notes"] as const,
  lists: () => [...noteKeys.all, "list"] as const,
  list: (params: NoteListParams) => [...noteKeys.lists(), params] as const,
  detail: (id: string) => [...noteKeys.all, "detail", id] as const,
};

export const noteListQuery = (params: NoteListParams) =>
  queryOptions({
    queryKey: noteKeys.list(params),
    queryFn: ({ signal }) => listNotes(params, signal),
    placeholderData: keepPreviousData,
  });

export const noteDetailQuery = (id: string) =>
  queryOptions({
    queryKey: noteKeys.detail(id),
    queryFn: ({ signal }) => getNote(id, signal),
  });

// Returning the promise keeps the button pending until the lists are fresh.
export function useCreateNote() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: createNote,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: noteKeys.lists() }),
  });
}

/** Used by update and archive, which both answer with the new note. */
function useStoreNote() {
  const queryClient = useQueryClient();
  return (note: Note) => {
    queryClient.setQueryData(noteKeys.detail(note.id), note);
    return queryClient.invalidateQueries({ queryKey: noteKeys.lists() });
  };
}

export function useUpdateNote(id: string) {
  return useMutation({
    mutationFn: (changes: Partial<NoteInput>) => updateNote(id, changes),
    onSuccess: useStoreNote(),
  });
}

export function useArchiveNote() {
  return useMutation({ mutationFn: archiveNote, onSuccess: useStoreNote() });
}

export function useDeleteNote() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: deleteNote,
    // Only the lists: refetching the deleted note would answer 404.
    onSuccess: () => queryClient.invalidateQueries({ queryKey: noteKeys.lists() }),
  });
}
