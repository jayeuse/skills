# Accessibility (WCAG 2.2 AA)

1. Use `<button>` for actions and `<a href>` for navigation. Do not put `onClick` on a `<div>`.
2. Every control has an accessible name, including icon buttons.
3. Keep a logical heading order and landmarks, and set the page language.
4. All of it works by keyboard, with visible focus and no traps.
5. Use native `<dialog>` or the project's accessible primitive. Return focus to the trigger on close.
6. Contrast: 4.5:1 for text, 3:1 for large text and controls. Do not rely on color alone.
7. Targets are at least 24 by 24 CSS pixels.
8. Announce errors (`role="alert"`) and background results (`role="status"`).
9. Give images `alt` text; use `alt=""` for decoration.
10. Honor `prefers-reduced-motion`. Offer a click alternative to dragging.
11. Check with keyboard and an automated tool. A clean automated score is not conformance.

   Wrong: `<button><TrashIcon /></button>`
   Correct: `<button aria-label="Delete First"><TrashIcon aria-hidden /></button>`
