"use client";

import type { SyntheticEvent } from "react";

import { SHOWS, SORTS, type NoteListParams } from "@/features/note/list-params";

const SHOW_LABELS = { all: "All notes", active: "Not archived", archived: "Archived" };
const SORT_LABELS = { "-created_at": "Newest first", created_at: "Oldest first", title: "Title" };
const FIELD = "rounded-md border px-3 py-1.5 text-sm";

type Props = {
  params: NoteListParams;
  onChange: (changes: Partial<NoteListParams>) => void;
};

export function NoteFilters({ params, onChange }: Props) {
  function search(event: SyntheticEvent<HTMLFormElement>) {
    event.preventDefault();
    const q = new FormData(event.currentTarget).get("q");
    onChange({ q: typeof q === "string" ? q.trim() : "" });
  }

  return (
    <div className="flex flex-wrap items-end gap-3">
      <form role="search" onSubmit={search} className="min-w-40 flex-1">
        <label className="flex flex-col gap-1 text-sm">
          Search
          {/* The key keeps the box in step with Back and Forward. */}
          <input
            key={params.q}
            name="q"
            type="search"
            maxLength={100}
            defaultValue={params.q}
            className={FIELD}
          />
        </label>
      </form>
      <label className="flex flex-col gap-1 text-sm">
        Show
        <select
          className={FIELD}
          value={params.show}
          onChange={(event) => {
            onChange({ show: SHOWS.find((show) => show === event.target.value) });
          }}
        >
          {SHOWS.map((show) => (
            <option key={show} value={show}>
              {SHOW_LABELS[show]}
            </option>
          ))}
        </select>
      </label>
      <label className="flex flex-col gap-1 text-sm">
        Sort
        <select
          className={FIELD}
          value={params.sort}
          onChange={(event) => {
            onChange({ sort: SORTS.find((sort) => sort === event.target.value) });
          }}
        >
          {SORTS.map((sort) => (
            <option key={sort} value={sort}>
              {SORT_LABELS[sort]}
            </option>
          ))}
        </select>
      </label>
    </div>
  );
}
