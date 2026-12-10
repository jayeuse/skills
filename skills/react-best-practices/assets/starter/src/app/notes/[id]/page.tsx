import Link from "next/link";
import { notFound } from "next/navigation";
import { z } from "zod";

import { NoteDetail } from "@/features/note/components/note-detail";

export default async function NotePage({ params }: PageProps<"/notes/[id]">) {
  const { id } = await params;
  // Route values are user input.
  if (!z.uuid().safeParse(id).success) notFound();

  return (
    <main className="flex flex-col gap-4 p-6">
      <Link href="/notes" className="underline">
        All notes
      </Link>
      <h1 className="text-xl font-semibold">Edit note</h1>
      <NoteDetail id={id} />
    </main>
  );
}
