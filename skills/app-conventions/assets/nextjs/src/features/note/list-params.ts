import { z } from "zod";

import { parsePage } from "@/lib/page";

export const SHOWS = ["all", "active", "archived"] as const;
export const SORTS = ["-created_at", "created_at", "title"] as const;

// URL input is untrusted: anything unknown falls back to the default.
const filterSchema = z.object({
  q: z.string().max(100).catch(""),
  show: z.enum(SHOWS).catch("all"),
  sort: z.enum(SORTS).catch("-created_at"),
});

export type NoteListParams = z.infer<typeof filterSchema> & { page: number };

export function parseListParams(search: Pick<URLSearchParams, "get">): NoteListParams {
  const filters = filterSchema.parse({
    q: search.get("q") ?? "",
    show: search.get("show"),
    sort: search.get("sort"),
  });
  return { ...filters, page: parsePage(search.get("page")) };
}

/** The shortest URL for these choices: defaults are left out. */
export function toSearch({ q, show, sort, page }: NoteListParams): string {
  const search = new URLSearchParams();
  if (q) search.set("q", q);
  if (show !== "all") search.set("show", show);
  if (sort !== "-created_at") search.set("sort", sort);
  if (page > 1) search.set("page", String(page));
  return search.toString();
}
