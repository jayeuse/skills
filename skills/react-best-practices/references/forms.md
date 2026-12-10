# Forms

Canonical code: `assets/starter/src/features/note/components/note-form.tsx`.

1. Use a `<form>` with an `onSubmit` handler, so Enter works.
2. Read values with `FormData` and check them with a Zod schema. Control an input only when its value drives other UI.
3. Client validation helps the user. The API validates again.
4. Give every input a visible label.
5. Show each error next to its field, with `aria-invalid` and `aria-describedby`, and announce it.
6. Map API 422 field errors back to their fields. Show 409 and other errors above the submit button.
7. Keep the input after a failure. Clear it only after success.
8. Disable submit while the request runs.
9. A controlled input takes `""`, never `undefined`, when empty.
10. If the project uses a form library, follow it.

   Wrong: `<input placeholder="Title" />`
   Correct: `<label>Title<input name="title" /></label>`
