import { Suspense } from "react";

import { ListSkeleton } from "@/components/skeleton";
import { NoteForm } from "@/features/note/components/note-form";
import { NoteList } from "@/features/note/components/note-list";

// A Server Component. Only the form and the list ship as client code.
export default function NotesPage() {
  return (
    <main className="grid gap-6 p-6 xl:h-dvh xl:grid-cols-[24rem_1fr] xl:grid-rows-[auto_minmax(0,1fr)]">
      <h1 className="text-xl font-semibold xl:col-span-2">Notes</h1>
      <section aria-labelledby="new-note" className="flex flex-col gap-3 xl:overflow-auto">
        <h2 id="new-note" className="font-medium">
          New note
        </h2>
        <NoteForm />
      </section>
      <section aria-labelledby="your-notes" className="flex flex-col gap-3 xl:overflow-auto">
        <h2 id="your-notes" className="font-medium">
          Your notes
        </h2>
        {/* useSearchParams needs a Suspense boundary. */}
        <Suspense fallback={<ListSkeleton />}>
          <NoteList />
        </Suspense>
      </section>
    </main>
  );
}
