"use client";

import { useQuery } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useState, type SyntheticEvent } from "react";

import { ConfirmButton } from "@/components/confirm-button";
import { LoadError } from "@/components/load-error";
import { LocalTime } from "@/components/local-time";
import { ListSkeleton } from "@/components/skeleton";
import { NoteFields, type FieldErrors } from "@/features/note/components/note-fields";
import { formErrors, readNoteForm } from "@/features/note/form";
import {
  noteDetailQuery,
  useArchiveNote,
  useDeleteNote,
  useUpdateNote,
} from "@/features/note/queries";
import type { Note, NoteInput } from "@/features/note/schema";
import { isStatus } from "@/lib/api";

export function NoteDetail({ id }: { id: string }) {
  const { data, error, refetch } = useQuery(noteDetailQuery(id));

  // An ended session or a removed note hides the old copy. Other errors keep it.
  if (error && (!data || [401, 403, 404].some((status) => isStatus(error, status)))) {
    return <LoadError error={error} what="this note" onRetry={() => refetch()} />;
  }
  if (!data) return <ListSkeleton rows={2} />;
  return <EditNote key={data.id} note={data} />;
}

function EditNote({ note }: { note: Note }) {
  const router = useRouter();
  const update = useUpdateNote(note.id);
  const archive = useArchiveNote();
  const remove = useDeleteNote();
  const [localErrors, setLocalErrors] = useState<FieldErrors>({});
  const { fields, general } = formErrors(localErrors, update.error);

  function submit(event: SyntheticEvent<HTMLFormElement>) {
    event.preventDefault();
    const result = readNoteForm(event.currentTarget);
    update.reset();
    if ("errors" in result) {
      setLocalErrors(result.errors);
      return;
    }
    setLocalErrors({});
    const changes: Partial<NoteInput> = {};
    if (result.data.title !== note.title) changes.title = result.data.title;
    if (result.data.body !== note.body) changes.body = result.data.body;
    if (Object.keys(changes).length > 0) update.mutate(changes);
  }

  return (
    <div className="flex max-w-2xl flex-col gap-4">
      <p className="text-muted text-sm">
        Last changed <LocalTime iso={note.updated_at} />
        {note.archived_at && (
          <>
            . Archived <LocalTime iso={note.archived_at} />
          </>
        )}
      </p>
      <form onSubmit={submit} noValidate className="flex flex-col gap-3">
        <NoteFields errors={fields} defaultTitle={note.title} defaultBody={note.body} />
        {general && (
          <p role="alert" className="text-danger text-sm">
            {general}
          </p>
        )}
        {update.isSuccess && <p role="status">Saved.</p>}
        <button
          type="submit"
          disabled={update.isPending}
          className="self-start rounded-md border px-4 py-2 disabled:opacity-50"
        >
          Save changes
        </button>
      </form>
      {(archive.isError || remove.isError) && (
        <p role="alert" className="text-danger text-sm">
          That did not work. Try again.
        </p>
      )}
      <div className="flex flex-wrap gap-3">
        {!note.archived_at && (
          <button
            type="button"
            disabled={archive.isPending}
            className="rounded-md border px-3 py-1.5 text-sm disabled:opacity-50"
            onClick={() => archive.mutate(note.id)}
          >
            Archive note
          </button>
        )}
        <ConfirmButton
          label="Delete note"
          question={`Delete "${note.title}"?`}
          confirmLabel="Delete for good"
          pending={remove.isPending}
          onConfirm={() => remove.mutate(note.id, { onSuccess: () => router.replace("/notes") })}
        />
      </div>
    </div>
  );
}
