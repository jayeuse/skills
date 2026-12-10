"use client";

import { useState, type SyntheticEvent } from "react";

import { NoteFields, type FieldErrors } from "@/features/note/components/note-fields";
import { formErrors, readNoteForm } from "@/features/note/form";
import { useCreateNote } from "@/features/note/queries";

export function NoteForm() {
  const create = useCreateNote();
  const [localErrors, setLocalErrors] = useState<FieldErrors>({});
  const { fields, general } = formErrors(localErrors, create.error);

  function submit(event: SyntheticEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const result = readNoteForm(form);
    create.reset();
    if ("errors" in result) {
      setLocalErrors(result.errors);
      return;
    }
    setLocalErrors({});
    create.mutate(result.data, { onSuccess: () => form.reset() });
  }

  return (
    <form onSubmit={submit} noValidate className="flex flex-col gap-3">
      <NoteFields errors={fields} />
      {general && (
        <p role="alert" className="text-danger text-sm">
          {general}
        </p>
      )}
      <button
        type="submit"
        disabled={create.isPending}
        className="self-start rounded-md border px-4 py-2 disabled:opacity-50"
      >
        Add note
      </button>
    </form>
  );
}
