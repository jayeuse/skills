# Testing

Canonical code: `assets/starter/src/test/` and `src/features/note/note.test.tsx`.

1. Test what the user sees and does, not state, hooks, or render counts.
2. Query by role or label. Use `userEvent`, and `findBy*` for things that appear later. Never sleep.
3. Mock the network with MSW, not your own hooks or components. MSW 3 uses `onUnhandledFrame: "error"`; the old `onUnhandledRequest` name is silently ignored.
4. Make a new `QueryClient` per test with retries off.
5. Cover success, waiting or empty, 401, validation, conflict, and a response that does not match the schema.
6. Vitest cannot render `async` Server Components. Test those in a real browser.
7. jsdom has no layout. Use Playwright for flows, responsive layout, focus order, and drag.
8. A defect found in the browser becomes a failing test before the fix.

   Wrong: `container.querySelector(".submit-btn")`
   Correct: `screen.getByRole("button", { name: "Add note" })`
