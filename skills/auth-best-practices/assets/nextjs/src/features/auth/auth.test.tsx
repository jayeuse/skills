import { focusManager, useQuery } from "@tanstack/react-query";
import { screen } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";
import { z } from "zod";

import { SessionGate } from "@/features/auth/components/session-gate";
import { apiFetch, apiSend } from "@/lib/api";
import { renderWithQuery } from "@/test/render";
import { server } from "@/test/server";

const ME = "*/api/v1/auth/me";
const LOGIN = "*/api/v1/auth/login";
const ana = { id: "01890a5d-ac96-774b-bcce-b302099a8057", username: "ana", role: "member" };
const problem = (status: number, detail: string) =>
  HttpResponse.json({ status, detail, request_id: "req-1" }, { status });
const signedOut = http.get(ME, () => problem(401, "Sign in first."));
const signedIn = http.get(ME, () => HttpResponse.json(ana));

const app = (
  <SessionGate>
    <h1>Private page</h1>
  </SessionGate>
);

async function fillIn(user: ReturnType<typeof renderWithQuery>["user"]) {
  await user.type(await screen.findByLabelText("Username"), "ana");
  await user.type(screen.getByLabelText("Password"), "correct horse battery staple");
  await user.click(screen.getByRole("button", { name: "Sign in" }));
}

describe("session gate", () => {
  it("shows the sign-in form instead of the page when signed out", async () => {
    server.use(signedOut);
    renderWithQuery(app);

    expect(await screen.findByRole("button", { name: "Sign in" })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Private page" })).not.toBeInTheDocument();
  });

  it("shows the page at once while the check runs, with no checking screen", () => {
    server.use(signedIn);
    renderWithQuery(app);

    expect(screen.getByRole("heading", { name: "Private page" })).toBeInTheDocument();
  });

  it("opens the page after sign-in", async () => {
    server.use(
      signedOut,
      http.post(LOGIN, () => HttpResponse.json(ana)),
    );
    const { user } = renderWithQuery(app);

    await fillIn(user);

    expect(await screen.findByRole("heading", { name: "Private page" })).toBeInTheDocument();
    expect(screen.getByText("ana")).toBeInTheDocument();
  });

  it("keeps the form and shows the reason after a wrong password", async () => {
    server.use(
      signedOut,
      http.post(LOGIN, () => problem(401, "Wrong username or password.")),
    );
    const { user } = renderWithQuery(app);

    await fillIn(user);

    expect(await screen.findByRole("alert")).toHaveTextContent("Wrong username or password.");
    expect(screen.getByLabelText("Username")).toHaveValue("ana");
  });

  it("returns to the form after sign-out", async () => {
    server.use(
      signedIn,
      http.post("*/api/v1/auth/logout", () => new HttpResponse(null, { status: 204 })),
    );
    const { user } = renderWithQuery(app);

    await user.click(await screen.findByRole("button", { name: "Sign out" }));

    expect(await screen.findByRole("button", { name: "Sign in" })).toBeInTheDocument();
  });

  it("returns to the form when the session ends during use", async () => {
    let ended = false;
    server.use(
      http.get(ME, () => (ended ? problem(401, "Sign in again.") : HttpResponse.json(ana))),
      http.get("*/api/v1/probe", () => {
        if (!ended) return new HttpResponse(null, { status: 204 });
        return problem(401, "Sign in again.");
      }),
    );
    function Probe() {
      const query = useQuery({
        queryKey: ["probe"],
        queryFn: () => apiSend("/probe", { method: "GET" }).then(() => "ok"),
      });
      return (
        <button type="button" onClick={() => void query.refetch()}>
          Reload
        </button>
      );
    }
    const { user } = renderWithQuery(
      <SessionGate>
        <Probe />
      </SessionGate>,
    );
    await screen.findByRole("button", { name: "Sign out" });

    ended = true;
    await user.click(screen.getByRole("button", { name: "Reload" }));

    expect(await screen.findByRole("button", { name: "Sign in" })).toBeInTheDocument();
  });
});

describe("password", () => {
  const done = () => new HttpResponse(null, { status: 204 });
  const NEW = "an entirely different long phrase";

  it("sets a first password with a one-time code, then asks to sign in", async () => {
    let sent: unknown;
    server.use(
      signedOut,
      http.post("*/api/v1/auth/reset", async ({ request }) => {
        sent = await request.json();
        return done();
      }),
    );
    const { user } = renderWithQuery(app);

    await user.click(await screen.findByRole("button", { name: "I have a one-time code" }));
    await user.type(screen.getByLabelText("One-time code"), " abc123 ");
    await user.type(screen.getByLabelText("New password"), NEW);
    await user.click(screen.getByRole("button", { name: "Save password" }));

    expect(await screen.findByRole("status")).toHaveTextContent("Password saved. Sign in.");
    expect(screen.getByRole("button", { name: "Sign in" })).toBeInTheDocument();
    expect(sent).toEqual({ token: "abc123", new_password: NEW });
  });

  it("shows why a password was refused", async () => {
    server.use(
      signedOut,
      http.post("*/api/v1/auth/reset", () => problem(422, "Use at least 15 characters.")),
    );
    const { user } = renderWithQuery(app);

    await user.click(await screen.findByRole("button", { name: "I have a one-time code" }));
    await user.type(screen.getByLabelText("One-time code"), "abc123");
    await user.type(screen.getByLabelText("New password"), "short");
    await user.click(screen.getByRole("button", { name: "Save password" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Use at least 15 characters.");
  });

  it("changes the password of the signed-in user", async () => {
    let sent: unknown;
    server.use(
      signedIn,
      http.post("*/api/v1/auth/password", async ({ request }) => {
        sent = await request.json();
        return done();
      }),
    );
    const { user } = renderWithQuery(app);

    await user.click(await screen.findByRole("button", { name: "Change password" }));
    await user.type(screen.getByLabelText("Current password"), "the old long password");
    await user.type(screen.getByLabelText("New password"), NEW);
    await user.click(screen.getByRole("button", { name: "Save password" }));

    expect(await screen.findByRole("status")).toHaveTextContent("Password changed.");
    expect(sent).toEqual({ current_password: "the old long password", new_password: NEW });
  });
});

describe("another tab", () => {
  it("drops the previous user's data when someone else signed in there", async () => {
    let who = ana;
    server.use(
      http.get(ME, () => HttpResponse.json(who)),
      http.get("*/api/v1/owner", () => HttpResponse.json(who.username)),
    );
    function Owned() {
      // Never stale, so only dropping the cache can change it.
      const query = useQuery({
        queryKey: ["owned"],
        queryFn: () => apiFetch("/owner", z.string()),
        staleTime: Infinity,
      });
      return <p>Notes of {query.data}</p>;
    }
    renderWithQuery(
      <SessionGate>
        <Owned />
      </SessionGate>,
    );
    await screen.findByText("Notes of ana");

    who = { ...ana, id: "01890a5d-ac96-774b-bcce-b302099a8058", username: "ben" };
    focusManager.setFocused(false);
    focusManager.setFocused(true);

    expect(await screen.findByText("Notes of ben")).toBeInTheDocument();
    focusManager.setFocused(undefined);
  });
});
