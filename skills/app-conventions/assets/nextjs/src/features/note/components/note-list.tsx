"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { usePathname, useRouter, useSearchParams } from "next/navigation";

import { ConfirmButton } from "@/components/confirm-button";
import { LoadError } from "@/components/load-error";
import { ListSkeleton } from "@/components/skeleton";
import { NoteFilters } from "@/features/note/components/note-filters";
import { parseListParams, toSearch, type NoteListParams } from "@/features/note/list-params";
import { noteListQuery, useDeleteNote } from "@/features/note/queries";
import { isStatus } from "@/lib/api";
import { PAGE_SIZE } from "@/lib/page";

const button = "rounded-md border px-3 py-1.5 text-sm disabled:opacity-50";

export function NoteList() {
  const router = useRouter();
  const pathname = usePathname();
  // Page, filters and sort live in the URL, so they survive reload and can be shared.
  const params = parseListParams(useSearchParams());

  const show = (next: NoteListParams) => {
    const search = toSearch(next);
    router.replace(search ? `${pathname}?${search}` : pathname);
  };

  return (
    <div className="flex flex-col gap-3">
      <NoteFilters
        params={params}
        // A new filter starts again at the first page.
        onChange={(changes) => show({ ...params, ...changes, page: 1 })}
      />
      <NoteResults params={params} goTo={(page) => show({ ...params, page })} />
    </div>
  );
}

type ResultsProps = { params: NoteListParams; goTo: (page: number) => void };

function NoteResults({ params, goTo }: ResultsProps) {
  const { page } = params;
  const offset = (page - 1) * PAGE_SIZE;
  const { data, error, isPlaceholderData, refetch } = useQuery(noteListQuery(params));
  const remove = useDeleteNote();

  // An ended session hides the old list. Other errors keep it on screen.
  if (error && (!data || isStatus(error, 401) || isStatus(error, 403))) {
    return <LoadError error={error} what="your notes" onRetry={() => refetch()} />;
  }
  if (!data) return <ListSkeleton />;

  const filtered = params.q !== "" || params.show !== "all";
  const emptyText = filtered ? "No notes match." : "No notes yet.";

  return (
    <div className="flex flex-col gap-3">
      {remove.isError && <p role="alert">The note was not deleted.</p>}
      {data.items.length === 0 ? (
        <p className="text-muted rounded-md border border-dashed p-4">
          {data.total === 0 ? emptyText : "No notes on this page."}
        </p>
      ) : (
        <ul className="flex flex-col gap-2" aria-busy={isPlaceholderData}>
          {data.items.map((note) => (
            <li key={note.id} className="flex items-start gap-3 rounded-md border p-3">
              <div className="min-w-0 flex-1">
                <h3 className="truncate font-medium">
                  <Link href={`/notes/${note.id}`} className="underline">
                    {note.title}
                  </Link>
                </h3>
                <p className="text-sm break-words whitespace-pre-wrap">{note.body}</p>
              </div>
              <ConfirmButton
                label={`Delete ${note.title}`}
                question={`Delete "${note.title}"?`}
                confirmLabel="Delete for good"
                pending={remove.isPending && remove.variables === note.id}
                onConfirm={() => remove.mutate(note.id)}
              />
            </li>
          ))}
        </ul>
      )}
      <nav aria-label="Pages" className="flex items-center gap-3">
        <button
          type="button"
          className={button}
          disabled={page <= 1}
          onClick={() => goTo(page - 1)}
        >
          Previous
        </button>
        <span className="text-sm">
          Page {page}, {data.total} notes
        </span>
        <button
          type="button"
          className={button}
          disabled={isPlaceholderData || offset + PAGE_SIZE >= data.total}
          onClick={() => goTo(page + 1)}
        >
          Next
        </button>
      </nav>
    </div>
  );
}
