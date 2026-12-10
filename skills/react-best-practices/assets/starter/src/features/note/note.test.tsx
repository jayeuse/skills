import { screen } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { describe, expect, it, vi } from "vitest";

import { NoteDetail } from "@/features/note/components/note-detail";
import { NoteForm } from "@/features/note/components/note-form";
import { NoteList } from "@/features/note/components/note-list";
import { renderWithQuery } from "@/test/render";
import { server } from "@/test/server";

const replace = vi.fn();
vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace }),
  usePathname: () => "/notes",
  useSearchParams: () => new URLSearchParams(),
}));

const URL = "*/api/v1/notes";
const note = {
  id: "01890a5d-ac96-774b-bcce-b302099a8057",
  title: "First",
  body: "Text",
  created_at: "2026-01-01T00:00:00.123456Z",
  updated_at: "2026-01-01T00:00:00.123456Z",
  archived_at: null,
};
const problem = (status: number, detail: string, errors?: object[]) =>
  HttpResponse.json({ status, detail, request_id: "req-1", errors }, { status });

describe("note list", () => {
  it("shows the notes from the API", async () => {
    server.use(http.get(URL, () => HttpResponse.json({ total: 1, items: [note] })));
    renderWithQuery(<NoteList />);

    expect(await screen.findByRole("heading", { name: "First" })).toBeInTheDocument();
  });

  it("asks the user to sign in on 401", async () => {
    server.use(http.get(URL, () => problem(401, "Authentication is not configured.")));
    renderWithQuery(<NoteList />);

    expect(await screen.findByRole("alert")).toHaveTextContent("Sign in to see your notes.");
  });

  it("reports a response that does not match the schema", async () => {
    server.use(http.get(URL, () => HttpResponse.json({ total: 1, items: [{ id: 5 }] })));
    renderWithQuery(<NoteList />);

    expect(await screen.findByRole("alert")).toHaveTextContent("We could not load your notes.");
  });

  it("asks before deleting, then reloads the list", async () => {
    let items = [note];
    let deletes = 0;
    server.use(
      http.get(URL, () => HttpResponse.json({ total: items.length, items })),
      http.delete(`${URL}/${note.id}`, () => {
        deletes += 1;
        items = [];
        return new HttpResponse(null, { status: 204 });
      }),
    );
    const { user } = renderWithQuery(<NoteList />);

    await user.click(await screen.findByRole("button", { name: "Delete First" }));
    expect(deletes).toBe(0);
    await user.click(screen.getByRole("button", { name: "Delete for good" }));

    expect(await screen.findByText("No notes yet.")).toBeInTheDocument();
  });

  it("hides loaded notes when the session ends", async () => {
    let signedIn = true;
    server.use(
      http.get(URL, () =>
        signedIn ? HttpResponse.json({ total: 1, items: [note] }) : problem(401, "Signed out."),
      ),
    );
    const { client } = renderWithQuery(<NoteList />);
    await screen.findByRole("heading", { name: "First" });

    signedIn = false;
    await client.invalidateQueries();

    expect(await screen.findByRole("alert")).toHaveTextContent("Sign in to see your notes.");
    expect(screen.queryByRole("heading", { name: "First" })).not.toBeInTheDocument();
  });
});

describe("note detail", () => {
  const detail = `${URL}/${note.id}`;

  it("says so when the note does not exist", async () => {
    server.use(http.get(detail, () => problem(404, "Note not found.")));
    renderWithQuery(<NoteDetail id={note.id} />);

    expect(await screen.findByRole("alert")).toHaveTextContent("We could not find this note.");
  });

  it("sends only the changed field", async () => {
    let sent: unknown;
    server.use(
      http.get(detail, () => HttpResponse.json(note)),
      http.patch(detail, async ({ request }) => {
        sent = await request.json();
        return HttpResponse.json({ ...note, body: "New" });
      }),
    );
    const { user } = renderWithQuery(<NoteDetail id={note.id} />);

    await user.clear(await screen.findByLabelText("Text"));
    await user.type(screen.getByLabelText("Text"), "New");
    await user.click(screen.getByRole("button", { name: "Save changes" }));

    expect(await screen.findByRole("status", { name: "" })).toHaveTextContent("Saved.");
    expect(sent).toEqual({ body: "New" });
  });

  it("archives and shows when", async () => {
    server.use(
      http.get(detail, () => HttpResponse.json(note)),
      http.post(`${detail}/archive`, () =>
        HttpResponse.json({ ...note, archived_at: "2026-02-01T00:00:00Z" }),
      ),
    );
    const { user } = renderWithQuery(<NoteDetail id={note.id} />);

    await user.click(await screen.findByRole("button", { name: "Archive note" }));

    expect(await screen.findByText(/Archived/)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Archive note" })).not.toBeInTheDocument();
  });

  it("returns to the list after a confirmed delete", async () => {
    server.use(
      http.get(detail, () => HttpResponse.json(note)),
      http.delete(detail, () => new HttpResponse(null, { status: 204 })),
    );
    const { user } = renderWithQuery(<NoteDetail id={note.id} />);

    await user.click(await screen.findByRole("button", { name: "Delete note" }));
    await user.click(screen.getByRole("button", { name: "Delete for good" }));

    await vi.waitFor(() => expect(replace).toHaveBeenCalledWith("/notes"));
  });
});

describe("note form", () => {
  it("sends the input and clears the form", async () => {
    let sent: unknown;
    server.use(
      http.post(URL, async ({ request }) => {
        sent = await request.json();
        return HttpResponse.json(note, { status: 201 });
      }),
    );
    const { user } = renderWithQuery(<NoteForm />);

    await user.type(screen.getByLabelText("Title"), "First");
    await user.click(screen.getByRole("button", { name: "Add note" }));

    await vi.waitFor(() => expect(screen.getByLabelText("Title")).toHaveValue(""));
    expect(sent).toEqual({ title: "First", body: "" });
  });

  it("blocks an empty title without calling the API", async () => {
    const { user } = renderWithQuery(<NoteForm />);

    await user.click(screen.getByRole("button", { name: "Add note" }));

    expect(screen.getByRole("alert")).toHaveTextContent("Enter a title.");
  });

  it("shows the API conflict message and keeps the input", async () => {
    server.use(http.post(URL, () => problem(409, "A note with this title already exists.")));
    const { user } = renderWithQuery(<NoteForm />);

    await user.type(screen.getByLabelText("Title"), "First");
    await user.click(screen.getByRole("button", { name: "Add note" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("already exists");
    expect(screen.getByLabelText("Title")).toHaveValue("First");
  });
});
