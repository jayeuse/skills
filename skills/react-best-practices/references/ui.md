# UI behavior and styling

The committed design is the source of truth. `ui-ux-pro-max` decides structure and `impeccable` decides visuals, when the project has them. The project's `AGENTS.md` wins over this file.

## Behavior

1. When wiring a designed page to an API, keep its layout and components. Mark a field the API does not store as not saved.
2. While waiting, show the page frame at once, then a skeleton shaped like the content after a short delay.
3. Never cover the screen to check a session or permission. Recheck silently, and act when it changed.
4. Motion belongs to the element the user acted on. Do not animate page navigation.
5. The layout explains the page: show real output, put steps in reading order, and name actions by their result.
6. Empty states keep the same structure as full ones. Put an explanation directly under its heading.
7. From 1280px wide, a still page fills the window: a header over panes that scroll on their own, not one narrow column. Check each role's view.
8. A destructive action asks first and names the thing (`components/confirm-button.tsx`).
9. Show API times in the viewer's time zone (`components/local-time.tsx`).

## Styling

1. Use the project's Tailwind tokens. The starter's neutral colors are placeholders.
2. Use `gap` for spacing between siblings.
3. With shadcn: use its components and variants before custom markup, `className` for layout only, and a title on every dialog. Check whether it is built on Base UI or Radix before using trigger props.

   Wrong: a full-screen "Checking your session..." before the page
   Correct: render the page frame, and redirect only if the session is gone
