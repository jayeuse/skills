import { screen } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { NoteList } from "@/features/note/components/note-list";
import { renderWithQuery } from "@/test/render";
import { server } from "@/test/server";

const replace = vi.fn();
let search = "";
vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace }),
  usePathname: () => "/notes",
  useSearchParams: () => new URLSearchParams(search),
}));

let asked = new URLSearchParams();
const empty = http.get("*/api/v1/notes", ({ request }) => {
  asked = new URL(request.url).searchParams;
  return HttpResponse.json({ total: 0, items: [] });
});

describe("note list filters", () => {
  beforeEach(() => {
    search = "";
    replace.mockClear();
    server.use(empty);
  });

  it("sends the filters from the URL to the API", async () => {
    search = "q=budget&show=archived&sort=title&page=2";
    renderWithQuery(<NoteList />);

    await screen.findByText("No notes match.");
    expect(Object.fromEntries(asked)).toEqual({
      q: "budget",
      archived: "true",
      sort: "title",
      limit: "20",
      offset: "20",
    });
  });

  it("ignores values in the URL that it does not offer", async () => {
    search = "show=everything&sort=owner_id";
    renderWithQuery(<NoteList />);

    await screen.findByText("No notes yet.");
    expect(asked.get("sort")).toBe("-created_at");
    expect(asked.has("archived")).toBe(false);
  });

  it("goes back to the first page when a filter changes", async () => {
    search = "sort=title&page=3";
    const { user } = renderWithQuery(<NoteList />);

    await user.selectOptions(screen.getByLabelText("Show"), "active");

    expect(replace).toHaveBeenCalledWith("/notes?show=active&sort=title");
  });

  it("searches when the user presses Enter", async () => {
    const { user } = renderWithQuery(<NoteList />);

    await user.type(screen.getByLabelText("Search"), " fuel {Enter}");

    expect(replace).toHaveBeenCalledWith("/notes?q=fuel");
  });
});
